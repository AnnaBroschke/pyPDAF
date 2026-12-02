"""Observation type B: observations of field B at grid points."""
import numpy as np
import pyPDAF

import config
import config_obsB as config_obs
import filter_options
import localisation
import log
import model
import parallelisation
import state_vector
import synthetic_obs


class ObsB:
    """Observation type B (Fortran: ``obs_B_pdafomi.F90``)

    The observations are read from ``<obs_path>_stepXX.txt`` (field of shape
    (ny, nx), missing values -999). Each process uses the observations in the
    columns of its local domain; PDAFomi.gather_obs collects the full
    observation vector. In pyPDAF the PDAF-OMI observation type is addressed
    by the index `i_obs`.

    Attributes
    ----------
    i_obs : int
        index of the observation type in PDAF-OMI
    obs_name : str
        name of the observation type
    filename : str
        path stub of the observation files
    doassim : int
        whether the observation type is assimilated
    disttype : int
        type of distance computation
    ncoord : int
        number of coordinates
    nrows : int
        number of grid points per observation in the observation operator
    obs_op_type : int
        type of observation operator for PDAFomi.obs_op_select
    rms_obs : float
        observation error standard deviation
    missing_value : float
        missing value in the observation files
    field : `state_vector.StateField`
        observed model field
    """

    def __init__(self, i_obs:int, pe:parallelisation.Parallelisation,
                 model_grid:model.ModelGrid, sv:state_vector.StateVector,
                 local:localisation.Localisation, synobs:synthetic_obs.SyntheticObs) -> None:
        self.i_obs:int = i_obs
        assert self.i_obs >= 1, 'observation count must start from 1'
        self.obs_name:str = config_obs.obs_name
        self.filename:str = config_obs.obs_path
        self.stub_synobs:str = config_obs.stub_synobs
        self.doassim:int = 0
        self.disttype:int = config_obs.disttype
        self.ncoord:int = config_obs.ncoord
        self.nrows:int = config_obs.nrows
        self.obs_op_type:int = config_obs.obs_op_type
        self.rms_obs:float = config_obs.rms_obs
        self.missing_value:float = config_obs.missing_value

        self.pe:parallelisation.Parallelisation = pe
        self.model_grid:model.ModelGrid = model_grid
        self.field:state_vector.StateField = sv.fields[config_obs.field]
        self.local:localisation.Localisation = local
        self.synobs:synthetic_obs.SyntheticObs = synobs
        self.firsttime:bool = True

    def init_dim(self, step:int, _dim_obs:int) -> int:
        """Read the observations and initialise the observation information

        Parameters
        ----------
        step : int
            current time step
        dim_obs : int
            dimension of observation vector

        Returns
        -------
        dim_obs : int
            full dimension of the observation vector of this type
        """
        if self.pe.mype_filter == 0:
            log.logger.info(f'Assimilate observations - obs type {self.obs_name}')

        self.doassim = 1
        pyPDAF.PDAFomi.set_disttype(self.i_obs, self.disttype)
        pyPDAF.PDAFomi.set_ncoord(self.i_obs, self.ncoord)
        pyPDAF.PDAFomi.set_obs_op_type(self.i_obs, self.obs_op_type)

        if self.pe.mype_filter == 0:
            log.logger.info(f'--- read observation at step {step}')
        obs_field:np.ndarray = np.loadtxt(f'{self.filename}_step{step:02d}.txt')

        # valid observations in the local columns; the field is stored
        # column-wise in the state vector
        offset:int = self.model_grid.offset_x_p
        nx_p:int = self.model_grid.nx_p
        obs_field_p:np.ndarray = obs_field[:, offset:offset + nx_p].ravel(order='F')
        condition:np.ndarray = obs_field_p > self.missing_value
        dim_obs_p:int = int(np.sum(condition))

        obs_p:np.ndarray
        ivar_obs_p:np.ndarray
        ocoord_p:np.ndarray
        id_obs_p:np.ndarray
        if dim_obs_p > 0:
            obs_p = obs_field_p[condition]
            # global coordinates of the observations (1-based grid indices)
            ocoord_p = np.zeros((self.ncoord, dim_obs_p), order='F')
            ocoord_p[0] = np.repeat(np.arange(1, nx_p + 1) + offset,
                                    self.model_grid.ny)[condition]
            ocoord_p[1] = np.tile(np.arange(1, self.model_grid.ny + 1), nx_p)[condition]
            # index of the observed element in the PE-local state vector (1-based)
            id_obs_p = np.zeros((self.nrows, dim_obs_p), dtype=np.intc, order='F')
            id_obs_p[0] = np.arange(1, obs_field_p.size + 1)[condition] + self.field.off
            ivar_obs_p = (1./self.rms_obs/self.rms_obs)*np.ones_like(obs_p)
            pyPDAF.PDAFomi.set_id_obs_p(self.i_obs, self.nrows, dim_obs_p, id_obs_p)
        else:
            # no observations: arrays of size 1 (as in Fortran)
            obs_p = np.zeros(1)
            ivar_obs_p = np.ones(1)
            ocoord_p = np.zeros((self.ncoord, 1), order='F')
            id_obs_p = np.ones((self.nrows, 1), dtype=np.intc, order='F')
            pyPDAF.PDAFomi.set_id_obs_p(self.i_obs, self.nrows, 1, id_obs_p)

        # twin experiment: replace the observations by synthetic observations
        if config.twin_experiment and config.filtertype != filter_options.FilterOptions.GENOBS:
            self.synobs.file_synobs = f'{self.stub_synobs}{self.pe.mype_filter:04d}.nc'
            obs_p = self.synobs.read(self.synobs.file_synobs, dim_obs_p, obs_p, step,
                                     1 - self.pe.mype_filter)

        dim_obs:int = pyPDAF.PDAFomi.gather_obs(self.i_obs, dim_obs_p, obs_p, ivar_obs_p,
                                                ocoord_p, self.ncoord, self.local.cradius)

        # store the localization parameters in PDAF-OMI
        pyPDAF.PDAFomi.set_localize_iso(self.i_obs, self.local.locweight,
                                        self.local.cradius, self.local.sradius)

        # generation of synthetic observations: initialise the file
        if config.filtertype == filter_options.FilterOptions.GENOBS and self.firsttime:
            self.synobs.file_synobs = f'{self.stub_synobs}{self.pe.mype_filter:04d}.nc'
            self.synobs.init_file(nx_p*self.model_grid.ny,
                                  self.synobs.file_synobs, 1)
            self.firsttime = False

        return dim_obs

    def obs_op(self, _step:int, state_p:np.ndarray, ostate:np.ndarray) -> np.ndarray:
        """Observation operator (type selected by `obs_op_type`)

        Parameters
        ----------
        step : int
            current time step
        state_p : ndarray
            PE-local state vector
        ostate : ndarray
            state vector in observation space

        Returns
        -------
        ostate : ndarray
            state vector in observation space
        """
        return pyPDAF.PDAFomi.obs_op_select(self.i_obs, state_p, ostate)

    def init_dim_obs_l(self, _domain_p:int, _step:int, _dim_obs:int, dim_obs_l:int) -> int:
        """Initialise the local observations of the current local analysis domain

        The coordinates of the domain are taken from PDAFlocal
        (set in `localisation.Localisation.init_dim_l_pdaf`).

        Parameters
        ----------
        domain_p : int
            index of the current local analysis domain
        step : int
            current time step
        dim_obs : int
            dimension of the full observation vector
        dim_obs_l : int
            dimension of the local observation vector

        Returns
        -------
        dim_obs_l : int
            dimension of the local observation vector
        """
        return pyPDAF.PDAFomi.get_dim_obs_l_iso(self.i_obs, self.local.locweight,
                                                self.local.cradius, self.local.sradius,
                                                dim_obs_l)

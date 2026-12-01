"""PDAF-OMI call-back functions for all observation types."""
import numpy as np

import config_obsA
import config_obsB
import localisation
import log
import model
import obs_a
import obs_b
import parallelisation
import state_vector
import synthetic_obs


class ObsFactory:
    """This class implements all user-supplied functions
    used by PDAF-OMI (Fortran: ``callback_obs_pdafomi.F90``)

    Attributes
    ----------
    pe : `parallelisation.Parallelisation`
        parallelisation object
    obs_list : list
        list of observation types
    nobs : int
        total number of observation types
    synobs : `synthetic_obs.SyntheticObs`
        synthetic observations
    """
    def __init__(self, pe:parallelisation.Parallelisation, model_grid:model.ModelGrid,
                 sv:state_vector.StateVector, local:localisation.Localisation) -> None:
        self.pe:parallelisation.Parallelisation = pe
        self.synobs:synthetic_obs.SyntheticObs = synthetic_obs.SyntheticObs()
        self.obs_list:list = []
        self.nobs:int = 0
        if config_obsA.assim:
            self.nobs += 1
            self.obs_list.append(obs_a.ObsA(self.nobs, pe, model_grid, sv, local,
                                            self.synobs))
        if config_obsB.assim:
            self.nobs += 1
            self.obs_list.append(obs_b.ObsB(self.nobs, pe, model_grid, sv, local,
                                            self.synobs))
        if pe.mype_ens == 0:
            log.logger.info(f'total number of observation types: {self.nobs}')

    def init_dim_obs_pdafomi(self, step:int, dim_obs:int) -> int:
        """initialise observation dimensions

        Parameters
        ----------
        step : int
            current time step
        dim_obs : int
            dimension of observation vector

        Returns
        -------
        dim_obs : int
            dimension of observation vector
        """
        dim_obs = 0
        for obs in self.obs_list:
            dim_obs = dim_obs + obs.init_dim(step, dim_obs)
        return dim_obs

    def obs_op_pdafomi(self, step:int, _dim_p:int, _dim_obs_p:int,
                       state_p:np.ndarray, ostate:np.ndarray) -> np.ndarray:
        """turn state vector to observation space

        Parameters
        ----------
        step : int
            current time step
        dim_p: int
            dimension of state vector on local processor
        dim_obs_p: int
            dimension of observation vector on local processor
        state_p : ndarray
            local PE state vector
        ostate : ndarray
            state vector in obs space

        Returns
        -------
        ostate : ndarray
            state vector in obs space
        """
        for obs in self.obs_list:
            if obs.doassim == 1:
                ostate = obs.obs_op(step, state_p, ostate)
        return ostate

    def init_dim_obs_l_pdafomi(self, domain_p:int, step:int, dim_obs:int, dim_obs_l:int) -> int:
        """initialise number of observations in each local domain

        Parameters
        ----------
        domain_p : int
            index of current local analysis domain
        step : int
            current time step
        dim_obs : int
            dimension of observation vector
        dim_obs_l : int
            dimension of local observation vector

        Returns
        -------
        dim_obs_l : int
            dimension of local observation vector
        """
        for obs in self.obs_list:
            dim_obs_l = obs.init_dim_obs_l(domain_p, step, dim_obs, dim_obs_l)
        return dim_obs_l

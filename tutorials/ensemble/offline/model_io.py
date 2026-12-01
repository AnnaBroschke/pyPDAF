"""Reading and writing of model fields."""
import os

import numpy as np

import config
import log
import model
import parallelisation
import state_vector


class ModelIO:
    """Reading and writing of the model fields (Fortran: ``io_pdaf_mod.F90``)

    The 2D fields (ny rows, nx columns) are stored column-wise in the state
    vector. The routines write into the given arrays and return them.
    As in the Fortran tutorial, reading the covariance matrix (NetCDF) is not
    active.

    Attributes
    ----------
    path_ini : str
        path to the initial ensemble and state files
    file_covar : str
        file holding the covariance matrix
    write_state : bool
        whether to write the state estimate
    write_ens : bool
        whether to write the ensemble
    write_var : bool
        whether to write the ensemble variance
    """

    def __init__(self, model_grid:model.ModelGrid, sv:state_vector.StateVector,
                 pe:parallelisation.Parallelisation) -> None:
        """constructor

        Parameters
        ----------
        model_grid : `model.ModelGrid`
            model grid object
        sv : `state_vector.StateVector`
            state vector object
        pe : `parallelisation.Parallelisation`
            parallelisation object
        """
        self.model_grid:model.ModelGrid = model_grid
        self.sv:state_vector.StateVector = sv
        self.pe:parallelisation.Parallelisation = pe
        self.path_ini:str = config.path_ini
        self.file_covar:str = config.file_covar
        self.write_state:bool = config.write_state
        self.write_ens:bool = config.write_ens
        self.write_var:bool = config.write_var

    def read_field(self, filename:str) -> np.ndarray:
        """Read a 2D field and return it as vector (column-wise)

        Parameters
        ----------
        filename : str
            name of the file

        Returns
        -------
        field : ndarray
            field as vector, shape (nx*ny,)
        """
        field:np.ndarray = np.loadtxt(filename)
        assert field.shape == (self.model_grid.ny, self.model_grid.nx), \
            f'{filename} has shape {field.shape}'
        return field.ravel(order='F')

    def read_ensstate(self, member:int, state_p:np.ndarray) -> np.ndarray:
        """Read ensemble member `member` (1-based) of all fields

        Parameters
        ----------
        member : int
            index of the ensemble member
        state_p : ndarray
            state vector

        Returns
        -------
        state_p : ndarray
            state vector holding the ensemble member
        """
        for field in self.sv.fields.values():
            filename:str = os.path.join(self.path_ini, f'ens{field.fname}_{member:02d}.txt')
            state_p[field.slice] = self.read_field(filename)
        return state_p

    def read_state(self, state_p:np.ndarray) -> np.ndarray:
        """Read the central state state{A,B}_ini.txt of all fields

        Parameters
        ----------
        state_p : ndarray
            state vector

        Returns
        -------
        state_p : ndarray
            state vector holding the central state
        """
        for field in self.sv.fields.values():
            filename:str = os.path.join(self.path_ini, f'state{field.fname}_ini.txt')
            state_p[field.slice] = self.read_field(filename)
        return state_p

    def read_covar(self, eofs_p:np.ndarray, svals:np.ndarray, state_p:np.ndarray
                   ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Read EOFs, singular values and mean state from `file_covar` (not active)"""
        if self.pe.mype_filter == 0:
            log.logger.info(f'--- read covariance information from {self.file_covar}')
        return eofs_p, svals, state_p

    def read_mean_covar(self, state_p:np.ndarray) -> np.ndarray:
        """Read the mean state from `file_covar` (not active)"""
        return state_p

    def write(self, step:int, state_p:np.ndarray, ens_p:np.ndarray,
              variance_p:np.ndarray) -> None:
        """Write state estimate, ensemble and variance

        The file names are {state,ens,variance}{A,B}[_member]_stepXX_{ini,for,ana}.txt

        Parameters
        ----------
        step : int
            time step (negative before the analysis)
        state_p : ndarray
            state estimate
        ens_p : ndarray
            ensemble
        variance_p : ndarray
            ensemble variance
        """
        anastr:str = 'ini' if step == 0 else ('for' if step < 0 else 'ana')
        stepstr:str = f'{abs(step):02d}'

        if self.write_state:
            for field in self.sv.fields.values():
                self.write_field(f'state{field.fname}_step{stepstr}_{anastr}.txt',
                                 state_p[field.slice])
        if self.write_ens:
            for member in range(ens_p.shape[1]):
                for field in self.sv.fields.values():
                    self.write_field(
                        f'ens{field.fname}_{member+1:02d}_step{stepstr}_{anastr}.txt',
                        ens_p[field.slice, member])
        if self.write_var:
            for field in self.sv.fields.values():
                self.write_field(f'variance{field.fname}_step{stepstr}_{anastr}.txt',
                                 variance_p[field.slice])

    def write_field(self, filename:str, fieldvec:np.ndarray) -> None:
        """Write one field as 2D array (ny rows, nx columns) on the first process

        Parameters
        ----------
        filename : str
            name of the file
        fieldvec : ndarray
            field as vector
        """
        if self.pe.mype_filter == 0:
            np.savetxt(filename, fieldvec.reshape((self.model_grid.ny, self.model_grid.nx),
                                                  order='F'))

"""Reading and writing of model fields."""
import os

from mpi4py import MPI
import numpy as np

import config
import log
import model
import parallelisation
import state_vector


class ModelIO:
    """Reading and writing of the model fields (Fortran: ``io_pdaf_mod.F90``)

    The 2D fields (ny rows, nx columns) are stored column-wise in the state
    vector. Each process reads the columns of its local domain; for writing,
    the local parts are gathered on the first process. The routines write
    into the given arrays and return them.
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
        """Read the local columns of a 2D field and return them as vector (column-wise)

        Parameters
        ----------
        filename : str
            name of the file

        Returns
        -------
        field : ndarray
            local part of the field as vector, shape (nx_p*ny,)
        """
        field:np.ndarray = np.loadtxt(filename)
        assert field.shape == (self.model_grid.ny, self.model_grid.nx), \
            f'{filename} has shape {field.shape}'
        offset:int = self.model_grid.offset_x_p
        return field[:, offset:offset + self.model_grid.nx_p].ravel(order='F')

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

    def write_field(self, filename:str, fieldvec_p:np.ndarray) -> None:
        """Gather one field on the first process and write it as 2D array (ny rows, nx columns)

        Since the field is stored column-wise and decomposed in x-direction,
        the local parts are simply concatenated (MPI_Gather).

        Parameters
        ----------
        filename : str
            name of the file
        fieldvec_p : ndarray
            local part of the field as vector
        """
        comm:MPI.Comm = MPI.Comm.f2py(self.pe.comm_filter)
        field:np.ndarray | None = None
        if self.pe.mype_filter == 0:
            field = np.empty(self.model_grid.nx*self.model_grid.ny)
        comm.Gather(np.ascontiguousarray(fieldvec_p), field, root=0)
        if self.pe.mype_filter == 0:
            assert field is not None
            np.savetxt(filename, field.reshape((self.model_grid.ny, self.model_grid.nx),
                                               order='F'))

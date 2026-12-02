"""State vector of the data assimilation system."""
from dataclasses import dataclass

from mpi4py import MPI

import log
import model
import parallelisation


@dataclass
class StateField:
    """Information on one model field in the state vector

    Attributes
    ----------
    name : str
        name of the field
    fname : str
        short name used in file names
    dim : int
        dimension of the field in the state vector
    off : int
        offset of the field in the state vector
    """
    name:str
    fname:str
    dim:int
    off:int = 0

    @property
    def slice(self) -> slice:
        """0-based slice of this field in the state vector"""
        return slice(self.off, self.off + self.dim)


class StateVector:
    """Setup of the state vector

    The PE-local state vector contains the local part of the model fields A
    and B one after the other::

        state_p = [ field A (nx_p*ny values) | field B (nx_p*ny values) ]

    Within a field, the 2D field (ny, nx) is stored column-wise, i.e.
    ``field.ravel(order='F')`` (Fortran: ``statevector_pdaf_mod.F90``).

    Attributes
    ----------
    fields : dict[str, StateField]
        fields of the state vector, accessible by name
    n_fields : int
        number of fields
    dim_state_p : int
        dimension of PE-local state vector
    dim_state : int
        dimension of global state vector
    dim_ens : int
        ensemble size
    """

    def __init__(self, model_grid:model.ModelGrid,
                 pe:parallelisation.Parallelisation, dim_ens:int, screen:int) -> None:
        """constructor

        Parameters
        ----------
        model_grid : `model.ModelGrid`
            model grid object
        pe : `parallelisation.Parallelisation`
            parallelisation object
        dim_ens : int
            ensemble size
        screen : int
            verbosity of the screen output
        """
        self.dim_ens:int = dim_ens
        self.fields:dict[str, StateField] = {
            'fieldA': StateField('fieldA', 'A', model_grid.nx_p*model_grid.ny),
            'fieldB': StateField('fieldB', 'B', model_grid.nx_p*model_grid.ny),
        }
        self.n_fields:int = len(self.fields)

        # offsets: the fields are stored one after the other
        offset:int = 0
        for field in self.fields.values():
            field.off = offset
            offset += field.dim

        self.dim_state_p:int = sum(field.dim for field in self.fields.values())
        self.dim_state:int = MPI.Comm.f2py(pe.comm_model).reduce(self.dim_state_p,
                                                                 op=MPI.SUM, root=0)
        self.print_info(pe, screen)

    def print_info(self, pe:parallelisation.Parallelisation, screen:int) -> None:
        """Print the setup of the state vector

        Parameters
        ----------
        pe : `parallelisation.Parallelisation`
            parallelisation object
        screen : int
            verbosity of the screen output
        """
        if pe.task_id == 1:
            if pe.mype_model == 0:
                log.logger.info('*** Setup of state vector ***')
                log.logger.info(f'--- Number of fields in state vector: {self.n_fields}')
                log.logger.info(f'{"proc.":>6s}  {"ID":>4s}  {"variable":>10s}  '
                                f'{"dimension":>10s}  {"offset":>10s}')
            if (pe.mype_model == 0 and screen <= 2) or screen > 2:
                for i, field in enumerate(self.fields.values()):
                    log.logger.info(f'{pe.mype_model:6d}  {i+1:4d}  {field.name:>10s}  '
                                    f'{field.dim:10d}  {field.off:10d}')
            if pe.npes_model > 1 and (screen > 2 or pe.mype_model == 0):
                log.logger.info(f'PE {pe.mype_model} process-local full state '
                                f'dimension: {self.dim_state_p}')
            if pe.mype_model == 0:
                log.logger.info(f'Global state dimension: {self.dim_state}')
        MPI.Comm.f2py(pe.comm_ens).Barrier()

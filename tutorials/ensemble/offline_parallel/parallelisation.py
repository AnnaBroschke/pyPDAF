"""Parallelisation of the data assimilation system."""
from mpi4py import MPI
import pyPDAF

import log


class Parallelisation:
    """MPI communicators for PDAF

    In the offline mode there is a single model task, and all processes
    compute the analysis. The communicators are initialised by
    ``pyPDAF.PDAF3.init_parallel`` (Fortran: ``init_parallel_pdaf.F90``).

    Attributes
    ----------
    n_modeltasks : int
        number of parallel model tasks (1 in the offline mode)
    comm_model : int
        Fortran handle of the model communicator
    mype_model : int
        rank in comm_model
    npes_model : int
        number of processes in comm_model
    comm_ens : int
        Fortran handle of the communicator of the entire ensemble
    mype_ens : int
        rank in comm_ens
    npes_ens : int
        number of processes in comm_ens
    comm_filter : int
        Fortran handle of the communicator of the processes computing the analysis
    mype_filter : int
        rank in comm_filter
    npes_filter : int
        number of processes in comm_filter
    task_id : int
        index of the model task of this process (1, ..., n_modeltasks)
    """

    def __init__(self, screen:int) -> None:
        """constructor

        Parameters
        ----------
        screen : int
            verbosity of the screen output of PDAF
        """
        self.n_modeltasks:int = 1
        # importing pyPDAF initialises MPI (through mpi4py), so the communicator
        # containing all processes has to be passed explicitly
        if not MPI.Is_initialized():
            MPI.Init()

        self.comm_model:int
        self.mype_model:int
        self.npes_model:int
        self.comm_filter:int
        self.mype_filter:int
        self.npes_filter:int
        self.task_id:int
        (self.n_modeltasks, self.comm_model, self.mype_model, self.npes_model,
         self.comm_filter, self.mype_filter, self.npes_filter,
         self.task_id) = pyPDAF.PDAF3.init_parallel(screen, 0, 0, 0, self.n_modeltasks,
                                                     MPI.COMM_WORLD.py2f())

        # communicator of the entire ensemble
        self.comm_ens:int = self.comm_model
        self.mype_ens:int = self.mype_model
        self.npes_ens:int = self.npes_model

        if self.mype_ens == 0:
            log.logger.info('+++++ PDAF offline mode +++++')
            log.logger.info('Data assimilation with PDAF')
            if self.npes_ens > 1:
                log.logger.info(f'Running on {self.npes_ens} MPI processes')
            else:
                log.logger.info('Running on 1 process')

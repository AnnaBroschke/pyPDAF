"""Model grid information."""
import numpy as np

import config
import log
import parallelisation


class ModelGrid:
    """Model information in PDAF

    In the offline mode there is no model; PDAF only needs the grid size and
    the grid coordinates (Fortran: ``initialize_grid.F90``, ``model_pdaf_mod.F90``).
    The grid is decomposed in x-direction: each process holds `nx_p` columns
    starting after column `offset_x_p`.

    Attributes
    ----------
    nx : int
        number of grid points in x-direction
    ny : int
        number of grid points in y-direction
    nx_p : int
        number of grid points in x-direction on local PE
    offset_x_p : int
        offset of the local PE domain in x-direction
    coords_x_p : ndarray
        PE-local coordinates in x-direction (grid point index, 1-based)
    coords_y_p : ndarray
        PE-local coordinates in y-direction (grid point index, 1-based)
    """

    def __init__(self, pe:parallelisation.Parallelisation) -> None:
        """constructor

        Parameters
        ----------
        pe : `parallelisation.Parallelisation`
            parallelisation object
        """
        self.nx:int = config.nx
        self.ny:int = config.ny

        if pe.mype_ens == 0:
            log.logger.info('INITIALIZE MODEL INFORMATION FOR PDAF OFFLINE MODE')
            log.logger.info('MODEL: 2D-2fields tutorial model')
            log.logger.info(f'Grid size: {self.nx} x {self.ny}')

        # model domain for each process (domain decomposition)
        self.nx_p:int = self.get_local_domain(pe)
        self.offset_x_p:int = self.nx_p*pe.mype_ens

        # global coordinates of the local grid points (1-based grid indices)
        self.coords_x_p:np.ndarray = np.arange(1, self.nx_p + 1, dtype=np.float64) \
                                     + self.offset_x_p
        self.coords_y_p:np.ndarray = np.arange(1, self.ny + 1, dtype=np.float64)

    def get_local_domain(self, pe:parallelisation.Parallelisation) -> int:
        """Compute the local domain size in x-direction

        Only numbers of processes that divide nx = 36 are supported.

        Parameters
        ----------
        pe : `parallelisation.Parallelisation`
            parallelisation object

        Returns
        -------
        nx_p : int
            number of grid points in x-direction on local PE
        """
        assert pe.npes_ens in (1, 2, 3, 4, 6, 9, 12, 18), \
            f'ERROR: Invalid number of processes {pe.npes_ens}'
        nx_p:int = self.nx // pe.npes_ens
        if pe.mype_ens == 0 and pe.npes_ens > 1:
            log.logger.info(f'-- Domain decomposition over {pe.npes_ens} processes')
            log.logger.info(f'-- local domain sizes (nx_p x ny): {nx_p} x {self.ny}')
        return nx_p

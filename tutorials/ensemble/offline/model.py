"""Model grid information."""
import numpy as np

import config
import log
import parallelisation


class ModelGrid:
    """Model information in PDAF

    In the offline mode there is no model; PDAF only needs the grid size and
    the grid coordinates (Fortran: ``initialize_grid.F90``, ``model_pdaf_mod.F90``).

    Attributes
    ----------
    nx : int
        number of grid points in x-direction
    ny : int
        number of grid points in y-direction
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

        self.coords_x_p:np.ndarray = np.arange(1, self.nx + 1, dtype=np.float64)
        self.coords_y_p:np.ndarray = np.arange(1, self.ny + 1, dtype=np.float64)

        if pe.mype_ens == 0:
            log.logger.info('INITIALIZE MODEL INFORMATION FOR PDAF OFFLINE MODE')
            log.logger.info('MODEL: 2D-2fields tutorial model')
            log.logger.info(f'Grid size: {self.nx} x {self.ny}')

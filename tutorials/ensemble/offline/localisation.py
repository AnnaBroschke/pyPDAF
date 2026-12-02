"""Local analysis domains for the localized filters."""
import numpy as np
import pyPDAF

import config
import model
import state_vector


class Localisation:
    """Local analysis domains and localization parameters

    Each element of the state vector is a local analysis domain; its local
    state vector contains only this element (``local_map = [0]``). The
    coordinates of all local domains are provided to PDAF with
    ``PDAFlocal.set_coords_p``; in each local analysis, ``init_dim_l_pdaf``
    sets the index and the coordinates of the current domain with
    ``PDAFlocal.set_domain`` (Fortran: ``init_pdaf.F90``,
    ``init_n_domains_cb_pdaf.F90``, ``init_dim_l_cb_pdaf.F90``).

    Attributes
    ----------
    locweight : int
        type of localization function
    cradius : float
        localization cut-off radius
    sradius : float
        support radius of the localization function
    n_dim : int
        number of coordinates of a local domain
    n_local_domains : int
        number of PE-local analysis domains
    local_map : ndarray
        offsets of the local state vector elements from the domain index
    coords_p : ndarray
        coordinates of all PE-local analysis domains, shape (n_dim, n_local_domains)
    """

    def __init__(self, model_grid:model.ModelGrid,
                 sv:state_vector.StateVector) -> None:
        """constructor

        Parameters
        ----------
        model_grid : `model.ModelGrid`
            model grid object
        sv : `state_vector.StateVector`
            state vector object
        """
        self.locweight:int = config.locweight
        self.cradius:float = config.cradius
        self.sradius:float = config.sradius

        self.n_dim:int = 2
        self.n_local_domains:int = sv.dim_state_p
        self.local_map:np.ndarray = np.zeros(1, dtype=np.intc)

        # (x, y) coordinates of each state vector element; within a field the
        # grid points are stored column-wise (y runs fastest)
        x:np.ndarray = np.repeat(model_grid.coords_x_p, model_grid.ny)
        y:np.ndarray = np.tile(model_grid.coords_y_p, model_grid.coords_x_p.size)
        self.coords_p:np.ndarray = np.asfortranarray(
            np.vstack([np.tile(x, sv.n_fields), np.tile(y, sv.n_fields)]))

    def set_coords(self) -> None:
        """Provide the coordinates of all local analysis domains to PDAF"""
        pyPDAF.PDAFlocal.set_coords_p(self.n_local_domains, self.n_dim, self.coords_p)

    def init_n_domains_pdaf(self, _step:int, _n_domains_p:int) -> int:
        """Return the number of PE-local analysis domains

        Parameters
        ----------
        step : int
            current time step
        n_domains_p : int
            number of PE-local analysis domains

        Returns
        -------
        n_domains_p : int
            number of PE-local analysis domains
        """
        return self.n_local_domains

    def init_dim_l_pdaf(self, _step:int, domain_p:int, dim_l:int) -> int:
        """Initialise the local analysis domain `domain_p`

        Parameters
        ----------
        step : int
            current time step
        domain_p : int
            index of the current local analysis domain (1-based)
        dim_l : int
            dimension of local state vector

        Returns
        -------
        dim_l : int
            dimension of local state vector
        """
        dim_l = self.local_map.size
        # indices of the local state vector elements in the PE-local state (1-based)
        id_lstate_in_pstate:np.ndarray = np.asarray(domain_p + self.local_map, dtype=np.intc)
        # coordinates of the local analysis domain
        coords_l:np.ndarray = np.ascontiguousarray(self.coords_p[:, domain_p - 1])
        pyPDAF.PDAFlocal.set_domain(dim_l, id_lstate_in_pstate, self.n_dim, coords_l)
        return dim_l

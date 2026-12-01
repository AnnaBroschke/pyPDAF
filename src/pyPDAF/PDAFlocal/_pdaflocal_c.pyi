# pylint: disable=unused-argument
"""Stub file for PDAFlocal module
"""
import numpy as np

def set_indices(dim_l: int, map: np.ndarray) -> None:
    r"""Set index vector to map local state vector to global state vectors.

    This is called in the user-supplied function `py__init_dim_l_pdaf`.
    This function only sets the mapping for given domain index `domain_p`
    between local state vector and global state vector.
    Each element of map is an index of the global state vector. The index starts from 1.

    E.g., map[0] = 2 means that the first element of local state vector is the
    2rd element of the global state vector.

    Parameters
    ----------
    dim_l : int
        Dimension of local state vector
    map : ndarray[np.intc, dim=1]
        Index array for mapping between local and global state vector
        shape: (dim_l,)
    """

def set_domain(dim_l: int, id_l_in_p: np.ndarray, ncoords_in: int,
               coords_l: np.ndarray) -> None:
    r"""Set the properties of the current local analysis domain.

    This is called in the user-supplied function `py__init_dim_l_pdaf`.
    It is an alternative to :func:`pyPDAF.PDAFlocal.set_indices`. In addition to
    the index vector that maps the local state vector to the global state vector,
    it stores the dimension of the local state vector and the coordinates of the
    local analysis domain in PDAF. The coordinates are used by
    :func:`pyPDAF.PDAFomi.get_dim_obs_l_iso` and its variants, so that the
    coordinates do not have to be passed by the user code.

    Each element of `id_l_in_p` is an index of the global state vector.
    The index starts from 1.

    Parameters
    ----------
    dim_l : int
        Dimension of local state vector
    id_l_in_p : ndarray[np.intc, dim=1]
        Index array for mapping between local and global state vector
        shape: (dim_l,)
    ncoords_in : int
        Number of coordinates of the local analysis domain
    coords_l : ndarray[np.float64, dim=1]
        Coordinates of the local analysis domain
        shape: (ncoords_in,)
    """

def set_coords_p(ndomains_in: int, ncoords_in: int, coords_p_in: np.ndarray) -> None:
    r"""Set the coordinates of all process-local analysis domains.

    The coordinates and the number of local analysis domains are stored in PDAF.
    The function is usually called once before the analysis step, e.g.,
    during the initialisation of PDAF, thus outside of the local analysis loop.
    With these coordinates, the local analysis domains can be initialised
    by PDAF-internal routines.

    Parameters
    ----------
    ndomains_in : int
        Number of process-local analysis domains
    ncoords_in : int
        Number of coordinates of a local analysis domain
    coords_p_in : ndarray[np.float64, dim=2]
        Coordinates of all process-local analysis domains
        shape: (ncoords_in, ndomains_in)
    """

def set_increment_weights(dim_l: int, weights: np.ndarray) -> None:
    r"""Initialises a PDAF_internal local array of increment weights.

    This is called in the user-supplied function `py__init_dim_l_pdaf`.

    The weights are applied in in :func:`pyPDAF.PDAFlocal.l2g_cb` where the local state vector
    is weighted by given weights. These can e.g. be used to apply a vertical localisation.

    In vertical localization, the local state vector is a full vertical column
    of the model grid. In this case, one can make the increment weight depending
    on the height (or depth) of a grid point.

    Another application is to implement weakly-coupled assimilation in which
    the local state vector contains all variables, but only a subset of them is updated.

    This is achieved by givening those element that should not be updated the weight 0.

    Parameters
    ----------
    dim_l : int
        Dimension of local state vector
    weights : ndarray[np.float64, dim=1]
        Weights array. Shape: (dim_l,)
    """

def clear_increment_weights() -> None:
    r"""Deallocates the local increment weight vector in
    :func:`pyPDAF.PDAFlocal.set_increment_weights`.
    """

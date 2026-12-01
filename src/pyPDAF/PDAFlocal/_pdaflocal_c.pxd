from pyPDAF.cfi_binding cimport CFI_cdesc_t
cdef extern void c__pdaflocal_set_indices(int* dim_l,
    int* map) noexcept nogil;

cdef extern void c__pdaflocal_set_domain(int* dim_l,
    int* id_l_in_p, int* ncoords_in, CFI_cdesc_t* coords_l) noexcept nogil;

cdef extern void c__pdaflocal_set_coords_p(int* ndomains_in,
    int* ncoords_in, CFI_cdesc_t* coords_p_in) noexcept nogil;

cdef extern void c__pdaflocal_set_increment_weights(int* dim_l,
    double* weights) noexcept nogil;

cdef extern void c__pdaflocal_clear_increment_weights() noexcept nogil;


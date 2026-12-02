"""Initialisation of the ensemble."""
import numpy as np
import pyPDAF

import config
import log
import model_io
import parallelisation


class Collector:
    """Here, the initial ensemble is read from files

    Options (``config.type_ens_init``, Fortran: ``init_ens_cb_pdaf.F90``):

    1. read the ensemble from files
    2. read the ensemble, and replace its mean by a central state read from file
    3. read the ensemble, and replace its mean by the mean of the covariance file
    4. generate the ensemble from a covariance matrix (2nd-order exact sampling)

    Attributes
    ----------
    io : `model_io.ModelIO`
        reading and writing of model fields
    pe : `parallelisation.Parallelisation`
        parallelisation object
    type_ens_init : int
        type of ensemble initialisation
    """
    def __init__(self, io:model_io.ModelIO,
                 pe:parallelisation.Parallelisation) -> None:
        self.io:model_io.ModelIO = io
        self.pe:parallelisation.Parallelisation = pe
        self.type_ens_init:int = config.type_ens_init

    def init_ens_pdaf(self, _filtertype:int, dim_p:int, dim_ens:int,
                      state_p:np.ndarray, uinv:np.ndarray, ens_p:np.ndarray,
                      status_pdaf:int) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
        """initialise the ensemble for DA

        Parameters
        ----------
        filtertype : int
            filter type
        dim_p : int
            dimension of state vector on local processor
        dim_ens : int
            ensemble size
        state_p : ndarray
            state vector on local processor
        uinv : ndarray
            inverse of matrix U (not used for ensemble filters)
        ens_p : ndarray
            ensemble matrix on local processor
        status_pdaf : int
            status flag of PDAF

        Returns
        -------
        state_p : ndarray
            state vector on local processor
        uinv : ndarray
            inverse of matrix U
        ens_p : ndarray
            ensemble matrix on local processor
        status_pdaf : int
            status flag of PDAF
        """
        if self.pe.mype_filter == 0:
            log.logger.info('Initialize state ensemble')
            if self.type_ens_init in (1, 2, 3):
                log.logger.info('--- read ensemble from files')
                if self.type_ens_init == 2:
                    log.logger.info('--- read central state from model files')
                elif self.type_ens_init == 3:
                    log.logger.info('--- read ensemble mean from covariance matrix file')
            elif self.type_ens_init == 4:
                log.logger.info('--- generate ensemble from covariance matrix '
                                'with 2nd-order exact sampling')
            else:
                log.logger.error('ERROR in init_ens_pdaf: no valid type for '
                                 'ensemble initialization')
            log.logger.info(f'--- Ensemble size: {dim_ens}')

        if self.type_ens_init in (1, 2, 3):
            # read the ensemble members
            for i in range(dim_ens):
                ens_p[:, i] = self.io.read_ensstate(i + 1, ens_p[:, i])

            if self.type_ens_init in (2, 3):
                # replace the ensemble mean by the central state
                if self.pe.mype_filter == 0:
                    log.logger.info('--- set ensemble mean state')
                state_mean, status_pdaf = pyPDAF.PDAF.diag_ensmean(dim_p, dim_ens,
                                                                   state_p, ens_p)
                state_p[:] = state_mean
                for i in range(dim_ens):
                    ens_p[:, i] -= state_p
                if self.type_ens_init == 2:
                    state_p = self.io.read_state(state_p)
                else:
                    state_p = self.io.read_mean_covar(state_p)
                for i in range(dim_ens):
                    ens_p[:, i] += state_p

        elif self.type_ens_init == 4:
            # sample the ensemble from the covariance matrix
            eofs:np.ndarray = np.zeros((dim_p, dim_ens - 1), order='F')
            svals:np.ndarray = np.zeros(dim_ens - 1)
            eofs, svals, state_p = self.io.read_covar(eofs, svals, state_p)
            if self.pe.mype_filter == 0:
                log.logger.info('--- generate state ensemble')
            _, state_mean, ens, status_pdaf = pyPDAF.PDAF.sample_ens(
                dim_p, dim_ens, eofs, svals, state_p, 1, status_pdaf)
            state_p[:] = state_mean
            ens_p[:, :] = ens

        return state_p, uinv, ens_p, status_pdaf

"""Pre- and post-processing of the ensemble."""
import numpy as np
import pyPDAF

import config
import log
import model_io
import parallelisation
import state_vector


class Prepost:
    """Pre- and post-processing (Fortran: ``prepost_cb_pdaf.F90``)

    Called by PDAF before the analysis (step < 0) and after the analysis
    (step > 0). It computes the ensemble standard deviation of each field,
    the observation statistics of PDAF-OMI and writes the output files.

    Attributes
    ----------
    sv : `state_vector.StateVector`
        state vector object
    io : `model_io.ModelIO`
        reading and writing of model fields
    pe : `parallelisation.Parallelisation`
        parallelisation object
    do_omi_obsstats : bool
        whether to compute observation statistics in PDAF-OMI
    """
    def __init__(self, sv:state_vector.StateVector, io:model_io.ModelIO,
                 pe:parallelisation.Parallelisation) -> None:
        self.sv:state_vector.StateVector = sv
        self.io:model_io.ModelIO = io
        self.pe:parallelisation.Parallelisation = pe
        self.do_omi_obsstats:bool = config.do_omi_obsstats

    def prepostprocess(self, step:int, dim_p:int, dim_ens:int, _dim_ens_p:int,
                       _dim_obs_p:int, state_p:np.ndarray, uinv:np.ndarray,
                       ens_p:np.ndarray, _flag:int
                       ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """pre- and post-processing of the ensemble

        Parameters
        ----------
        step : int
            current time step (negative before the analysis)
        dim_p : int
            dimension of state vector on local processor
        dim_ens : int
            ensemble size
        dim_ens_p : int
            ensemble size on local processor
        dim_obs_p : int
            dimension of observation vector on local processor
        state_p : ndarray
            state vector on local processor
        uinv : ndarray
            inverse of matrix U
        ens_p : ndarray
            ensemble matrix on local processor
        flag : int
            status flag of PDAF

        Returns
        -------
        state_p : ndarray
            state vector on local processor
        uinv : ndarray
            inverse of matrix U
        ens_p : ndarray
            ensemble matrix on local processor
        """
        anastr:str = 'ini' if step == 0 else ('for' if step < 0 else 'ana')
        if self.pe.mype_filter == 0:
            if step == 0:
                log.logger.info('Analyze initial state ensemble')
            elif step < 0:
                log.logger.info('Analyze and write forecasted state ensemble')
            else:
                log.logger.info('Analyze and write assimilated state ensemble')

        # ensemble mean and standard deviation of each field
        ens_stddev:dict[str, float] = {}
        for field in self.sv.fields.values():
            state_f, ens_stddev[field.name], _ = pyPDAF.PDAF.diag_stddev(
                field.dim, dim_ens, np.ascontiguousarray(state_p[field.slice]),
                np.asfortranarray(ens_p[field.slice]), 1, self.pe.comm_filter)
            state_p[field.slice] = state_f

        if self.pe.mype_filter == 0:
            log.logger.info('Ensemble standard deviation (estimated RMS error)')
            for name, stddev in ens_stddev.items():
                log.logger.info(f'{"stddev-" + anastr:>13s} {name:>10s} {stddev:12.4E}')

        # ensemble variance (do_mean=0: state_p holds the ensemble mean)
        _, variance_p, _, _ = pyPDAF.PDAF.diag_variance(dim_p, dim_ens, state_p, ens_p,
                                                        0, 0, self.pe.comm_filter)

        # observation statistics of PDAF-OMI
        if self.do_omi_obsstats:
            pyPDAF.PDAFomi.diag_diffstats(0, 1 - self.pe.mype_filter)

        # write output files
        self.io.write(step, state_p, ens_p, variance_p)

        return state_p, uinv, ens_p

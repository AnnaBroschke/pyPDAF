"""The data assimilation system."""
import numpy as np
import pyPDAF

import collector
import config
import filter_options
import localisation
import log
import model
import model_io
import obs_factory
import parallelisation
import prepost_processing
import state_vector


class PDAFsystem:
    """Data assimilation system in the offline mode

    (Fortran: ``init_pdaf.F90``, ``assimilate_pdaf.F90``, ``finalize_pdaf.F90``)

    Attributes
    ----------
    pe : `parallelisation.Parallelisation`
        parallelisation object
    model_grid : `model.ModelGrid`
        model grid object
    filter_options : `filter_options.FilterOptions`
        filter options
    sv : `state_vector.StateVector`
        state vector object
    local : `localisation.Localisation`
        local analysis domains
    io : `model_io.ModelIO`
        reading and writing of model fields
    obs : `obs_factory.ObsFactory`
        observation types
    step : int
        time step of the offline analysis
    """

    def __init__(self, pe:parallelisation.Parallelisation,
                 model_grid:model.ModelGrid) -> None:
        if pe.mype_ens == 0:
            log.logger.info('INITIALIZE PDAF - OFFLINE MODE')
        self.pe:parallelisation.Parallelisation = pe
        self.model_grid:model.ModelGrid = model_grid
        self.filter_options = filter_options.FilterOptions()
        self.sv = state_vector.StateVector(model_grid, pe, dim_ens=config.dim_ens,
                                           screen=config.screen)
        self.local = localisation.Localisation(model_grid, self.sv)
        self.io = model_io.ModelIO(model_grid, self.sv, pe)
        self.obs = obs_factory.ObsFactory(pe, model_grid, self.sv, self.local)
        self.step:int = config.step

    def init_pdaf(self, screen:int) -> None:
        """Initialise PDAF

        PDAF3.init calls `collector.Collector.init_ens_pdaf`. Afterwards, the
        coordinates of the local analysis domains are provided to PDAF.

        Parameters
        ----------
        screen : int
            verbosity of the screen output of PDAF
        """
        filter_param_i:np.ndarray = np.array([self.sv.dim_state_p, self.sv.dim_ens],
                                             dtype=np.intc)
        filter_param_r:np.ndarray = np.array([self.filter_options.forget])
        cltor:collector.Collector = collector.Collector(self.io, self.pe)

        status:int
        _, _, status = pyPDAF.PDAF3.init(self.filter_options.filtertype,
                                         self.filter_options.subtype, self.step,
                                         filter_param_i, len(filter_param_i),
                                         filter_param_r, len(filter_param_r),
                                         cltor.init_ens_pdaf, screen)
        status = self.filter_options.set_parameters(status)
        assert status == 0, f'ERROR {status} in initialization of PDAF - stopping! ' \
                            f'(PE {self.pe.mype_ens})'

        # in pyPDAF the PDAF-OMI observation types are allocated by number
        pyPDAF.PDAFomi.init(self.obs.nobs)

        # coordinates of all local analysis domains
        self.local.set_coords()

    def assimilate(self) -> None:
        """Perform the analysis (or generate synthetic observations)"""
        prepost = prepost_processing.Prepost(self.sv, self.io, self.pe)
        status:int = 0
        if self.filter_options.filtertype != filter_options.FilterOptions.GENOBS:
            status = pyPDAF.PDAF3.assim_offline(self.obs.init_dim_obs_pdafomi,
                                                self.obs.obs_op_pdafomi,
                                                self.local.init_n_domains_pdaf,
                                                self.local.init_dim_l_pdaf,
                                                self.obs.init_dim_obs_l_pdafomi,
                                                prepost.prepostprocess, status)
        else:
            status = pyPDAF.PDAF3.generate_obs_offline(self.obs.init_dim_obs_pdafomi,
                                                       self.obs.obs_op_pdafomi,
                                                       self.obs.synobs.get_obs_pdaf,
                                                       prepost.prepostprocess)
        assert status == 0, f'ERROR {status} in PDAF3_assim_offline - stopping! ' \
                            f'(PE {self.pe.mype_ens})'

    def finalise(self) -> None:
        """Print timing and memory information and finalise PDAF"""
        pyPDAF.PDAF.print_info(11)
        if self.pe.mype_ens == 0:
            pyPDAF.PDAF.print_info(3)
        pyPDAF.PDAF.finalize()

"""Options of the data assimilation method."""
import pyPDAF

import config


class FilterOptions:
    """Here, we provide all filter options

    Attributes
    ----------
    filtertype : int
        the type of filter used
        1=SEIK, 2=EnKF, 3=LSEIK, 4=ETKF, 5=LETKF, 6=ESTKF, 7=LESTKF
        8=LEnKF, 9=NETF, 10=LNETF, 11=LKNETF, 12=PF, 100=GENOBS, 200=3DVar
    subtype : int
        Variants of each DA scheme check https://pdaf.awi.de/trac/wiki/AvailableOptionsforInitPDAF
    type_forget : int
        type of forgetting factor
    forget : float
        forgetting factor
    inflate : float
        inflation factor
    type_trans : int
        type of ensemble transformation
    type_sqrt : int
        type of transform matrix square-root
    observe_ens : int
        (0) apply H also to ensemble mean; (1) apply H only to ensemble states
    type_obs_init : int
        initialize observations (0) before or (1) after the prepoststep
    type_winf, limit_winf, pf_res_type, pf_noise_type, pf_noise_amp : int, float
        options of the particle filters
    type_hyb, hyb_gamma, hyb_kappa : int, float
        options of the LKNETF
    """

    # filter types (Fortran: PDAF_DA_* constants)
    NETF:int = 9
    LNETF:int = 10
    LKNETF:int = 11
    PF:int = 12
    GENOBS:int = 100

    def __init__(self) -> None:
        self.filtertype:int = config.filtertype
        self.subtype:int = config.subtype
        self.type_forget:int = config.type_forget
        self.forget:float = config.forget
        self.inflate:float = config.inflate
        self.type_trans:int = config.type_trans
        self.type_sqrt:int = config.type_sqrt
        self.observe_ens:int = config.observe_ens
        self.type_obs_init:int = config.type_obs_init
        self.type_winf:int = config.type_winf
        self.limit_winf:float = config.limit_winf
        self.pf_res_type:int = config.pf_res_type
        self.pf_noise_type:int = config.pf_noise_type
        self.pf_noise_amp:float = config.pf_noise_amp
        self.type_hyb:int = config.type_hyb
        self.hyb_gamma:float = config.hyb_gamma
        self.hyb_kappa:float = config.hyb_kappa

    def set_parameters(self, status:int) -> int:
        """Set the additional parameters of the filter in PDAF

        Parameters
        ----------
        status : int
            status flag of PDAF

        Returns
        -------
        status : int
            status flag of PDAF
        """
        status = pyPDAF.PDAF.set_iparam(5, self.type_forget, status)
        status = pyPDAF.PDAF.set_iparam(6, self.type_trans, status)
        status = pyPDAF.PDAF.set_iparam(7, self.type_sqrt, status)
        status = pyPDAF.PDAF.set_iparam(8, self.observe_ens, status)
        status = pyPDAF.PDAF.set_iparam(9, self.type_obs_init, status)
        status = pyPDAF.PDAF.set_rparam(10, self.inflate, status)

        if self.filtertype in (self.NETF, self.LNETF):
            status = pyPDAF.PDAF.set_iparam(4, self.pf_noise_type, status)
            status = pyPDAF.PDAF.set_iparam(7, self.type_winf, status)
            status = pyPDAF.PDAF.set_rparam(2, self.limit_winf, status)
            status = pyPDAF.PDAF.set_rparam(3, self.pf_noise_amp, status)
        if self.filtertype == self.PF:
            status = pyPDAF.PDAF.set_iparam(4, self.pf_noise_type, status)
            status = pyPDAF.PDAF.set_iparam(6, self.pf_res_type, status)
            status = pyPDAF.PDAF.set_iparam(7, self.type_winf, status)
            status = pyPDAF.PDAF.set_rparam(2, self.limit_winf, status)
            status = pyPDAF.PDAF.set_rparam(3, self.pf_noise_amp, status)
        if self.filtertype == self.LKNETF:
            status = pyPDAF.PDAF.set_iparam(4, self.type_hyb, status)
            status = pyPDAF.PDAF.set_rparam(2, self.hyb_gamma, status)
            status = pyPDAF.PDAF.set_rparam(3, self.hyb_kappa, status)
        return status

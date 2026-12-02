"""Configuration of the offline data assimilation system.

This file corresponds to the default settings in the Fortran tutorial
(``assim_pdaf_mod.F90``, ``init_pdaf.F90``, ``io_pdaf_mod.F90``). All options can
be changed on the command line with ``-name value`` (see command_line.py),
using the same names as in the Fortran tutorial.
"""
import os

#### Paths ####
# path to the initial ensemble files ens{A,B}_XX.txt and states state{A,B}_ini.txt
path_ini:str = os.path.join('..', '..', 'inputs')
# file holding the covariance matrix (only for type_ens_init 3, 4; NetCDF reading
# is not active, as in the Fortran tutorial)
file_covar:str = os.path.join('..', 'generate_covar', 'covar.nc')

#### Output ####
# write the state estimate state{A,B}_stepXX_{for,ana}.txt
write_state:bool = True
# write the ensemble ens{A,B}_YY_stepXX_{for,ana}.txt
write_ens:bool = False
# write the ensemble variance variance{A,B}_stepXX_{for,ana}.txt
write_var:bool = False

#### Model ####
# number of grid points in x-direction
nx:int = 36
# number of grid points in y-direction
ny:int = 18

#### Offline analysis ####
# time step of the offline analysis (selects the observation file)
step:int = 1
# initialization of the ensemble
# (1) read ensemble from files
# (2) read ensemble and replace its mean by the central state state{A,B}_ini.txt
# (3) read ensemble and replace its mean by the mean from file_covar
# (4) sample the ensemble from the covariance matrix in file_covar
type_ens_init:int = 1
# observation-related settings
# (0) apply H also to ensemble mean; (1) apply H only to ensemble states
observe_ens:int = 0
# initialize observations (0) before or (1) after the call to the prepoststep
type_obs_init:int = 0
# whether to run a twin experiment with synthetic observations
twin_experiment:bool = False
# whether to compute observation statistics in PDAF-OMI
do_omi_obsstats:bool = True

#### PDAF ####
# verbosity of the PDAF screen output
screen:int = 2
# number of ensemble members
dim_ens:int = 6

#### filter options ####
# the type of filter used
# 1=SEIK, 2=EnKF, 3=LSEIK, 4=ETKF, 5=LETKF, 6=ESTKF, 7=LESTKF
# 8=LEnKF, 9=NETF, 10=LNETF, 11=LKNETF, 12=PF, 100=GENOBS,
# 200=3DVar
# For a simplified documentation, see: https://pdaf.awi.de/trac/wiki/AvailableOptionsforInitPDAF
filtertype:int = 6
# Variants of each DA scheme check https://pdaf.awi.de/trac/wiki/AvailableOptionsforInitPDAF
subtype:int = 0
# type of forgetting factor
# - (0) fixed
# - (1) global adaptive
# - (2) local adaptive for LSEIK/LETKF/LESTKF
type_forget:int = 0
# forgetting factor
forget:float = 1.0
# inflation factor (PDAF_set_rparam(10))
inflate:float = 1.0

#### transformation-related options for Kalman filter (KF) #####
# type of ensemble transformation
type_trans:int = 0
# Ways of doing square-root of the transform matrix
# (0) symmetric square root, (1) Cholesky decomposition
type_sqrt:int = 0
# rank to be considered for inversion of HPH in analysis of EnKF
rank_ana_enkf:int = 0

#### particle filters and LKNETF ####
# type of weights inflation for NETF/LNETF/PF
type_winf:int = 0
# limit for weights inflation
limit_winf:float = 0.5
# type of hybrid weight for LKNETF
type_hyb:int = 3
# hybrid filter weight for state in LKNETF
hyb_gamma:float = 0.8
# hybrid norm for LKNETF (uninitialised in Fortran; recommended: dim_ens)
hyb_kappa:float = 0.0
# resampling type for PF
pf_res_type:int = 1
# type of perturbing noise in PF
pf_noise_type:int = 0
# noise amplitude in PF (uninitialised in Fortran)
pf_noise_amp:float = 0.0

#### localisation options ####
# Type of localization function (0: constant, 1: exponential decay,
# 2: 5th order polynomial, 3: 5th order polynomial with regulated weight)
locweight:int = 2
# localization cut-off radius in grid points
cradius:float = 5.0
# Support radius for localization function (default: cradius)
sradius:float = cradius

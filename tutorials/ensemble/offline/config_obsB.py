"""Configuration of observation type B (observations of field B at grid points)."""
import os

# name of the observation
obs_name:str = 'B'
# path stub of the observation files, the files are <obs_path>_stepXX.txt
obs_path:str = os.path.join('..', '..', 'inputs', 'obsB')
# stub of the file names for synthetic observations
stub_synobs:str = 'obsB_syn_'
# Switch for assimilating observation type B
assim:bool = False
# Observation error standard deviation
rms_obs:float = 0.25
# Type of distance computation to use for localization
# 0=Cartesian 1=Cartesian periodic
disttype:int = 0
# Number of coordinates use for distance computation
ncoord:int = 2
# Number of grid points used by the observation operator for one observation
# (1: observation at grid point)
nrows:int = 1
# Type of observation operator applied by PDAFomi.obs_op_select
# (1) grid point, (2) grid average, (3) linear interpolation, (4) gather only
obs_op_type:int = 1
# name of the model field observed by this observation type
field:str = 'fieldB'
# missing value in the observation
missing_value:float = -999.

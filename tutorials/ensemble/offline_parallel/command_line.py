"""Change the configuration on the command line.

This replaces the Fortran routine ``PDAF_parse`` used in the tutorial
(``parsing_pdaf.F90``, ``init_pdaf_parse.F90``). An option ``-name value``
overwrites the corresponding variable in the configuration modules. The
option names are those of the Fortran tutorial, e.g.::

    python main.py -filtertype 7 -dim_ens 9 -assim_B T -write_ens T

The type of a value is taken from the default value of the variable.
Logicals can be given as T, F, .true., .false., True or False.
"""
import sys
import types

import config
import config_obsA
import config_obsB

# Options for the observation types: command line name -> (module, variable)
OBS_OPTIONS:dict[str, tuple[types.ModuleType, str]] = {
    'assim_A': (config_obsA, 'assim'),
    'assim_B': (config_obsB, 'assim'),
    'rms_obs_A': (config_obsA, 'rms_obs'),
    'rms_obs_B': (config_obsB, 'rms_obs'),
    'file_obs_A': (config_obsA, 'obs_path'),
    'file_obs_B': (config_obsB, 'obs_path'),
}


def to_bool(text:str) -> bool:
    """Convert a Fortran or Python style logical to bool

    Parameters
    ----------
    text : str
        logical value, e.g. T, F, .true., .false.

    Returns
    -------
    value : bool
        logical value
    """
    value:str = text.strip().strip('.').lower()
    if value in ('true', 't', '1'):
        return True
    if value in ('false', 'f', '0'):
        return False
    raise ValueError(f'Cannot interpret "{text}" as logical')


def set_option(module:types.ModuleType, name:str, text:str) -> None:
    """Set variable `name` of `module` from a command line string

    Parameters
    ----------
    module : module
        configuration module
    name : str
        name of the variable
    text : str
        value given on the command line
    """
    old = getattr(module, name)
    if isinstance(old, bool):
        value = to_bool(text)
    elif isinstance(old, int):
        value = int(text)
    elif isinstance(old, float):
        value = float(text.replace('d', 'e').replace('D', 'e'))
    else:
        value = text
    setattr(module, name, value)


def parse(argv:list[str] | None = None) -> None:
    """Overwrite the configuration by command line options

    The support radius `sradius` is set to `cradius` unless it is given
    explicitly (as in the Fortran tutorial).

    Parameters
    ----------
    argv : list[str]
        command line arguments (default: sys.argv[1:])
    """
    args:list[str] = sys.argv[1:] if argv is None else argv
    assert len(args) % 2 == 0, f'options must be given as -name value pairs: {args}'
    sradius_given:bool = False
    for key, text in zip(args[::2], args[1::2]):
        assert key.startswith('-'), f'invalid command line option {key}'
        name:str = key[1:]
        if name in OBS_OPTIONS:
            module, var = OBS_OPTIONS[name]
            set_option(module, var, text)
        elif hasattr(config, name):
            set_option(config, name, text)
            sradius_given = sradius_given or name == 'sradius'
        else:
            raise ValueError(f'unknown command line option {key}')
    if not sradius_given:
        config.sradius = config.cradius

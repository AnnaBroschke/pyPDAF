"""Offline data assimilation with PDAF and domain decomposition (Fortran: ``main.F90``).

Run from this directory, e.g.::

    mpiexec -n 4 python main.py -filtertype 7 -dim_ens 9
    mpiexec -n 12 python main.py -filtertype 6 -dim_ens 9 -assim_A F -assim_B T -write_ens T

All options are defined in config.py and config_obs{A,B}.py and can be
changed on the command line (command_line.py).
"""
import command_line
import config
import log
import model
from parallelisation import Parallelisation
from pdaf_system import PDAFsystem


def main():
    command_line.parse()
    pe = Parallelisation(screen=1)
    model_grid = model.ModelGrid(pe)
    das = PDAFsystem(pe, model_grid)
    das.init_pdaf(screen=config.screen)

    if pe.mype_ens == 0:
        log.logger.info('PDAF offline mode: START ASSIMILATION')
    das.assimilate()
    if pe.mype_ens == 0:
        log.logger.info('PDAF offline mode: EXITED ASSIMILATION')

    das.finalise()


if __name__ == '__main__':
    main()

# pyPDAF tutorials until PDAF 3.1

Python translations of the PDAF tutorial codes of PDAF up to version 3.1
(`PDAF/tutorial/` in PDAF 3.1, `tutorial/tutorial_untilPDAF3.1/` in PDAF 3.2).
They use a model with a single field (plus a 2-field variant).

Since PDAF 3.2 the tutorials use a new model with 2 fields and a new code
structure; the Python translations of these are in `../ensemble/` and `../3dvar/`.
The codes here are kept for reference, as in PDAF.

| Directory | Fortran original |
|---|---|
| `offline_2D_serial`, `offline_2D_parallel` | offline mode |
| `online_2D_serialmodel`, `online_2D_serialmodel_2fields` | online mode, serial model |
| `online_2D_parallelmodel`, `..._fullpar`, `..._fullpar_1fpe` | online mode, parallel model |
| `3dvar/` | 3D-Var variants |
| `plotting/`, `verification/` | plot scripts, Fortran reference outputs and check scripts |

Each directory contains a README with run and verification instructions.

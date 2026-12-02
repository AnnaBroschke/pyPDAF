# ensemble/offline_parallel (pyPDAF)

Python translation of `tutorial/ensemble/offline_parallel` of PDAF 3.2: the
offline mode of `../offline` with the model state distributed over several
MPI processes. The code is that of `../offline` (structure of `pyPDAF/example`);
only the classes affected by the domain decomposition differ.

## Domain decomposition

The grid is decomposed in x-direction: each process holds `nx_p = nx / nproc`
columns, starting after column `offset_x_p = nx_p * rank`. Only process
counts dividing nx = 36 are supported (1, 2, 3, 4, 6, 9, 12, 18).

| Class | Change compared to `../offline` |
|---|---|
| `model.ModelGrid` | `nx_p`, `offset_x_p`; `coords_x_p` holds the global x-coordinates of the local columns |
| `state_vector.StateVector` | the fields have the local dimension `nx_p * ny` |
| `model_io.ModelIO` | `read_field` reads the local columns; `write_field` gathers the local parts on the first process (`MPI_Gather`) |
| `obs_a.ObsA`, `obs_b.ObsB` | observations of the local columns, global coordinates, PE-local state indices |

(Fortran: `src/initialize_grid.F90`, `model_pdaf_mod.F90`, `statevector_pdaf_mod.F90`,
`io_pdaf_mod.F90`, `obs_{A,B}_pdafomi.F90`; the generic routines are unchanged.)

## Run and verify

The cases of PDAF's `tutorial/ensemble/runtests.sh`; the results are compared
with the references of the serial offline case, run from `tutorials/ensemble/`:

```bash
conda activate pyPDAF
(cd offline_parallel && mpiexec -n 4 python main.py -filtertype 7 -dim_ens 9 -screen 1 -write_ens T)
python ../verification/check.py offline_parallel ensemble_offline_lestkf
(cd offline_parallel && mpiexec -n 12 python main.py -filtertype 6 -dim_ens 9 -screen 1 -write_ens T)
python ../verification/check.py offline_parallel ensemble_offline_estkf
(cd offline_parallel && mpiexec -n 4 python main.py -filtertype 7 -dim_ens 9 -screen 1 -assim_A F -assim_B T -write_ens T)
python ../verification/check.py offline_parallel ensemble_offline_lestkf_obsB
(cd offline_parallel && mpiexec -n 4 python main.py -filtertype 7 -dim_ens 9 -screen 1 -type_ens_init 2 -write_ens T)
python ../verification/check.py offline_parallel ensemble_offline_lestkf_ensinit2
```

## Note

With global filters, PDAF-OMI uses only the process-local observations on each
process. With many processes, a process can hold no observations, and PDAF calls
the observation operator with an observation vector of length 0. This requires
pyPDAF with support for zero-length arrays in the call-back functions
(`_asarray_*` helpers in `src/pyPDAF/pdaf_c_cb_interface.pyx`).

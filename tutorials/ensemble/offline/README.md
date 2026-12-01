# ensemble/offline (pyPDAF)

Python translation of `tutorial/ensemble/offline` of PDAF 3.2 (revised
tutorial, model with the 2 fields A and B). The code follows the structure of
`pyPDAF/example`: settings in `config*.py`, one class per task.

Requires pyPDAF built against PDAF 3.2 (currently PDAF_devel), because it uses
`PDAFlocal.set_coords_p`, `PDAFlocal.set_domain`, `PDAFomi.set_obs_op_type`,
`PDAFomi.obs_op_select`, `PDAFomi.set_localize_iso` and `PDAFomi.get_dim_obs_l_iso`.

## Run

```bash
conda activate pyPDAF
cd tutorials/ensemble/offline
python main.py -filtertype 7 -dim_ens 9                 # LESTKF
python main.py -filtertype 6 -dim_ens 9 -write_ens T    # ESTKF, also write the ensemble
python main.py -filtertype 7 -dim_ens 9 -assim_A F -assim_B T
```

The options have the same names as in the Fortran tutorial; their defaults are
in `config.py` and `config_obs{A,B}.py`. Outputs: `state{A,B}_stepXX_{for,ana}.txt`,
with `-write_ens T` also `ens{A,B}_YY_stepXX_...`, with `-write_var T` also
`variance{A,B}_stepXX_...`. The screen output of the Python code goes through
the logger in `log.py` (stderr).

## Verification

The cases of PDAF's `tutorial/ensemble/runtests.sh`, run from `tutorials/ensemble/`:

```bash
(cd offline && python main.py -filtertype 7 -dim_ens 9 -screen 1 -write_ens T)
python ../verification/check.py offline ensemble_offline_lestkf
(cd offline && python main.py -filtertype 6 -dim_ens 9 -screen 1 -write_ens T)
python ../verification/check.py offline ensemble_offline_estkf
(cd offline && python main.py -filtertype 7 -dim_ens 9 -screen 1 -assim_A F -assim_B T -write_ens T)
python ../verification/check.py offline ensemble_offline_lestkf_obsB
(cd offline && python main.py -filtertype 7 -dim_ens 9 -screen 1 -type_ens_init 2 -write_ens T)
python ../verification/check.py offline ensemble_offline_lestkf_ensinit2
```

## Correspondence to the Fortran files

| Python | Fortran |
|---|---|
| `main.py` | `src_generic/main.F90` |
| `config.py`, `config_obs{A,B}.py`, `command_line.py` | defaults in `assim_pdaf_mod`, `init_pdaf`, `io_pdaf_mod`, `obs_*_pdafomi`; `parsing_pdaf`, `init_pdaf_parse` (`PDAF_parse`) |
| `parallelisation.py` (`Parallelisation`) | `src_generic/init_parallel_pdaf.F90`, `parallel_pdaf_mod.F90` |
| `model.py` (`ModelGrid`) | `src/initialize_grid.F90`, `model_pdaf_mod.F90` |
| `state_vector.py` (`StateVector`) | `src/statevector_pdaf_mod.F90` |
| `filter_options.py` (`FilterOptions`) | `PDAF_set_iparam/rparam` calls in `src/init_pdaf.F90` |
| `localisation.py` (`Localisation`) | coordinates in `src/init_pdaf.F90`, `init_n_domains_cb_pdaf`, `init_dim_l_cb_pdaf` |
| `model_io.py` (`ModelIO`) | `src/io_pdaf_mod.F90` |
| `collector.py` (`Collector`) | `src_generic/init_ens_cb_pdaf.F90` |
| `obs_a.py`, `obs_b.py`, `obs_factory.py` | `src/obs_{A,B}_pdafomi.F90`, `src/callback_obs_pdafomi.F90` |
| `synthetic_obs.py` (`SyntheticObs`) | `src_generic/synobs_pdaf_mod.F90`, `get_obs_cb_pdaf.F90` |
| `prepost_processing.py` (`Prepost`) | `src_generic/prepost_cb_pdaf.F90` |
| `pdaf_system.py` (`PDAFsystem`) | `src/init_pdaf.F90`, `assimilate_pdaf.F90`, `finalize_pdaf.F90` |

## Notes

* As in Fortran, reading the covariance matrix (`type_ens_init` 3, 4) and the
  files for synthetic observations use NetCDF code that is not active.
* Only observation types that are assimilated are created (as in
  `pyPDAF/example`); their PDAF-OMI index is assigned in this order.
* Unknown command line options raise an error (Fortran's `PDAF_parse` ignores them).

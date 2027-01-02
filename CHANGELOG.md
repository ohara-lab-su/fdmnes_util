# Changelog

[![lang-en](https://img.shields.io/badge/lang-en-red.svg)](CHANGELOG.md)
[![lang-ja](https://img.shields.io/badge/lang-ja-yellow.svg)](CHANGELOG.ja.md)
[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Ffdmnes_util-181717?logo=github)](https://github.com/ohara-lab-su/fdmnes_util/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/fdmnes_util/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.en.html)

The [Japanese changelog](CHANGELOG.ja.md) is the source for this translation.

## v0.1.24 (2027-01-02)

- Fixed four-decimal rounding of cell lengths, angles and fractional coordinates in FdmStructure.render(). Reading the written values back now preserves the original numbers. Existing input files are unchanged.

## v0.1.23 (2026-12-31)

- Display XAS and LDOS on a photon energy axis or place the Fermi level at zero or a chosen coordinate. Three bundled scripts use the shared calculation for curves and markers.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- `average_sites()` checks the independent site count and total number of equivalent atoms before weighting by multiplicity. Use `named=True` in `on_grid()` and `compare_transitions()` to select curves by name.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- Use `windowed_spectra()` to select the same display interval for multiple curves and `save_figure()` to save a figure while keeping it open.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.1.22 (2026-12-31)

- `AnalyzeFdmXasLdos` reads raw and convolved XAS and the LDOS of the absorber
  and its neighbors from one calculation. Keep each original energy grid or
  interpolate the curves onto a grid you specify.
  <!-- K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- `compare_transitions()` checks inputs, site multiplicities and run logs for
  dipole-only and quadrupole-enabled calculations. It verifies the transition
  terms before interpolation. Use `compare_convolutions()` to compare convolved
  spectra from the finite difference and Green function methods.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- Four bundled scripts now share energy conversion, SD column checks and
  averaging, and XAS and LDOS retrieval, or reuse an open raw XAS reader.
  `PlotFdmXasLdos` lets you choose separate display and scaling intervals
  and match the vertical limits of multiple panels.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.1.21 (2026-12-31)

- Read the calculation method, energy settings and polarization-resolved absorption from logs produced by the November 5, 2026 revision of FDMNES.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- `AnalyzeFdmXas.transition_terms()` checks the sum of the dipole, interference and quadrupole terms against the raw absorption spectrum and returns each term per absorber. It can also compare the dipole term with a separate dipole-only calculation.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->
- Read the absorber displacement with `FdmInp.get_dpos()` and select neighbors by element and distance with `FdmBav.select_ldos_shell()`. `AnalyzeFdmXas.average()` now also accepts pairs of energy and intensity arrays on a common grid.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.1.20 (2026-12-31)

- Added the editable `fdXAS_LDOS.py` script to plot XANES before and after convolution with absorber p-LDOS, save a PNG and display the figure.
- For single-site calculations in the 2026 format, compare the BAV atom table with SD files to detect missing, unexpected or empty files. The calculation example enables `Density_all` and checks the completion record and SD output.
- Added multi-panel plots, vertical scaling over a selected interval and intensity conversion per absorber. Scripts share SD format selection, energy referencing and structure output.

## v0.1.19 (2026-12-24)

- bugfix
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.1.18 (2026-12-24)

- bugfix
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.1.17 (2026-12-22)

- Use the Python selected by `python` when running Python files directly.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.1.16 (2026-12-22)

- Exposed the installed distribution version through the package
  `__version__` and `version.py`'s `version()`. Manage the version in
  pyproject.toml.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.1.15 (2026-12-18)

### Type annotation fixes

- Standardized type annotations using `typing` for calculation inputs, BAV
  analysis, structure files, result file management, and the CLI. The return
  annotation of `FdmBav.select_reader()` now uses forward references to the
  version-specific readers.
- Arguments, return values, and file formats are unchanged from v0.1.13.
  The minimum Python version remains 3.10.

## v0.1.13 (2026-12-07)

### Changed

- `FdmInp.set_green()` now takes no arguments. Call it to select multiple scattering. For a new input using the standard finite difference method, omit the call. When editing a saved input, use `remove_block("Green")` to remove the keyword.
- The bundled rutile TiO₂ input example defaults to the standard finite difference method and includes a commented `set_green()` call for selecting multiple scattering.
- Refactored file I/O, execution logging, command-line option resolution, and data selection for analysis and plotting.

## v0.1.12 (2026-12-05)

### Added

- Added `FdmInp.set_dpos(dx, dy, dz)` for 2026-format inputs. It writes the three components of the absorbing atom's displacement in Å to `Dpos` and preserves `Absorber` and the `Crystal` or `Molecule` section.
- Added `fdmnes_util install example` to copy the rutile TiO₂ input and runner examples.

### Documentation

- Updated the Japanese and English README, Pages usage guide, API reference, and troubleshooting guide. Added a commented displacement setting to the rutile TiO₂ input example.

## v0.1.11 (2026-12-04)

### Bug fixes

- The rutile TiO₂ runner now regenerates the input from the current settings in `make_input.py`. This replaces the hardcoded selection of `R7A.inp`. The input script overwrites a same-named input and returns its path. The runner displays the selected path and passes it to `FdmRun`. To use a saved input, switch the commented lines in the runner.
- Fixed an unresolved heading link in the Japanese and English Pages usage guides by linking directly to the API reference document.

### Documentation

- Documented input regeneration, overwriting, and saved-input mode in the Japanese and English READMEs, Pages usage guides, and script guides.

## v0.1.10 (2026-12-04)

### Added

- Added `set_z_absorber()` and `set_quadrupole()` for absorber selection and transitions, and `set_allsite()` and `set_nonexc()` for site-resolved spectra and the core-hole model.
- Added `set_scf()`, `set_scf_exc()`, `set_r_self()`, `set_n_self()`, `set_p_self()`, and `set_delta_e_conv()` for self-consistent calculations, `set_adimp()` for finite-difference grid spacing, `set_polarize()` for polarization, and `set_energpho()` for photon-energy output.
- Added `set_density()`, `set_density_all()`, `set_density_comp()`, `set_lmax_dosout()`, and `set_header()` for density of states and output headers, plus `set_gamma_hole()`, `set_gaussian()`, `set_ecent()`, `set_elarg()`, and `set_gamma_max()` for broadening.

### Documentation and examples

- Documented the settings in the `FdmInp` docstrings, both READMEs, the usage guides, and the API references. Added `example/make_input.py` to generate an input from a rutile TiO₂ POSCAR and `example/run_fdmnes.py` to run the saved input.

## v0.1.9 (2026-11-23)

### Bug fixes

- Added dedicated methods for setting the energy grid, absorption edge, absorbing sites, and output prefix when building an FDMNES input in Python. The README and bundled calculation examples now use those methods.
- Documented the input editing methods in the README. Use `set_structure()` for crystal and molecule sections. For options without a dedicated method, use `set_keyword()` with the keyword and its data rows.
- Documented the SAE naming convention in the README. Uppercase `FD` identifies ready-to-run commands, and lowercase `fd` identifies scripts to edit for a particular sample or analysis. The README also explains how the convention came from Professor Oguchi's HiLAPW utilities and how the Python migration made the underlying operations reusable.

### Documentation

- Updated the Japanese and English READMEs and usage guides to build new inputs with `FdmInp(None, format_year=2026)`. They explain that saving supplies the terminating `End` and that `from_text()` opens input text already held in a string.

## v0.1.8 (2026-11-23)

### Bug fixes

- FDMNES standard output is displayed while the calculation runs and saved to `fdmnes-*.log` in the working directory.

## v0.1.7 (2026-11-23)

### Bug fixes

- Running `./FDrun.py` without arguments uses the existing `fdmfile.txt` in the current directory. If the job list is missing, the command reports an error before launching FDMNES.
- Specifying an input, as in `./FDrun.py Cu_inp.txt`, writes a one-job `fdmfile.txt` before launching FDMNES. The command replaces an existing list or creates a new one. The list remains after the run.
- FDMNES standard output and standard error are passed directly to the caller. FDMNES writes results according to `Filout`, resolving relative paths against the directory containing `fdmfile.txt`. At runtime, `fdmfile.txt` is the only file written by `FdmRun` itself.
- `FdmRun.run()` and `run_fdmfile()` return the executable's `subprocess.CompletedProcess`. `run_inputs()` returns the result of each run in input order.

## v0.1.6 (2026-11-23)

### Bug fixes

- Fixed an issue where `FDrun.py` did not display standard output during calculations. The same output is saved to `fdmnes-*.log` in the working directory.

## v0.1.5 (2026-11-23)

### Bug fixes

- On Linux, `fdmnes_util install` grants the owner execute permission so that copied scripts can be run directly.
- Updated the `FDrun.py` example to `./FDrun.py Cu_inp.txt` and explained that the positional input is registered as one job in `fdmfile.txt` at runtime.

## v0.1.4 (2026-11-23)

### Bug fixes

- Aligned the descriptions printed by `install script list` and `install list`. The commands display each script on one line, with the script name and a short Japanese description in two columns.

## v0.1.3 (2026-11-23)

### Bug fixes

- Fixed the argument error in `fdmnes_util install script list`. It now displays the same list as `install list`.
- Registered the hyphenated `fdmnes-util` command with the same operations as `fdmnes_util`.

## v0.1.2 (2026-11-23)

### Running calculations

- `FdmRun.run()` runs one input, `inp.txt` by default. An input name can also be supplied, as in `run("Cu.inp")`. A missing input produces an error before FDMNES starts. Python temporarily writes a one-job `fdmfile.txt` and restores its previous state when the run ends.
- To use an existing job list, specify `FdmRun.run_fdmfile()` or `FDrun.py --fdmfile`. The runner checks that the listed inputs exist and launches FDMNES with the list as written.
- `FdmRun.run_inputs()` manages input order in Python and launches FDMNES once per input. It returns the log paths in execution order. The timeout applies to the full sequence.

### Examples and distribution files

- `fdmnes_util install` and `install script` copy all example scripts to the current directory. A single script can be selected by name, as in `install FDplot_XAS`. `install list` shows the name used for selection and a Japanese description on each line.
- Added examples at the top of `FDrun.py` and `FDmanual_examples.py` for specifying an input, using an existing job list, saving an input before running it, and creating an input from POSCAR. The Japanese and English usage guides were updated to match. [Usage guide](docs/en/usage.md)
- Included the Apache License 2.0 `LICENSE` added to the repository after the v0.1.1 tag.

## v0.1.1 (2026-11-22)

### Input preparation and sequential execution

- `FdmInp` can create and edit 2026-format `*.inp` files. `from_text()` opens input text, and `from_poscar()` imports the POSCAR structure through `vasp_util` and `FdmStructure`. Keyword blocks can be added, replaced, or removed. The calculation radius can change at specified energies, and `save()` writes the input. The default reading format remains 2016.
- `FdmRun.run_inputs()` runs several inputs in the order specified in Python and restores the previous contents of the temporary `fdmfile.txt` when finished. The release includes `FDmanual_examples.py`, with the manual's FCC copper, magnetite, and FeO₆ examples and an example that creates an input from POSCAR. [Usage guide](docs/en/usage.md)
- Included `FDrun.py`, `FDconv_sites.py`, `FDplot_SD.py`, and `FDplot_SCF.py` in the distribution. These scripts were announced in the v0.1.0 changelog and were missing from the v0.1.0 tag.

### Shared script code and documentation

- Moved and renamed `FdmConvolutionInputs`, used by `FDmakeCconvAllsite.py`, to `fdmnes_util.util.site_convolution_job_preparer.SiteConvolutionJobPreparer`. It prepares site-specific `conv_N.inp` files and `fdmfile.txt` from numbered raw XAS outputs.
- Moved and renamed `DosPlotSample` to `fdmnes_util.util.dos_plot_workflow.DosPlotWorkflow` and `FdmResultFiles` to `fdmnes_util.util.result_file_operations.ResultFileOperations`. The former prepares LDOS and PDOS plots, and the latter organizes calculation results in bulk. The corresponding commands now call these classes.
- Revised class and module docstrings in Japanese and documented the supported input and output filenames and patterns. Updated the Japanese and English API references and the command audit. [API reference](docs/en/manual_reference.md) · [Command audit](scripts/COMMAND_AUDIT.md)

## v0.1.0 (2026-11-22)

Added provisional sequential execution for FDMNES and support for input and output formats checked against the November 5, 2026 release.

### Running calculations (provisional, sequential)

- `FdmRun.run()` launches FDMNES with one specified input or the jobs listed in `fdmfile.txt` in the working directory. If the job list is missing, it uses `read_pdb.inp`. Jobs run in list order. `FdmRun` prevents simultaneous launches in the same working directory.
- Standard output and standard error are saved to a log for each run. A timeout can be set. The runner reports an error if the executable exits with a nonzero status or reports `STOP`. A `fdmfile.txt` temporarily replaced for a single-input run is restored afterwards.

### 2026 input and output formats

- **BAV.** Selects `FdmBav2026` when the revision line matches the November 5, 2026 release. `FdmBav.get_scf_history()` returns pairs of cycle numbers and total energies in eV, with `None` for energies that were not recorded. The existing `get_n_scf_loop()` and `get_scf_toten()` methods can also read records from this release.
- **SD.** `FdmSd` identifies complex spherical harmonic projections and f-orbital columns from the headers and delegates to `FdmSd2026`. It can also be selected with `format_year=2026`. Standard columns use the existing 2016 and 2020 readers.
- **Calculation inputs.** `FdmInp` defaults to `FdmInp2016`, which contains the original implementation. With `format_year=2026`, it can read multiple absorbing sites and the input files, weights, shifts, and cutoffs for a convolution. It can also generate inputs with `Density_comp` and `Lmax_DOSout`.
- **Convolved XAS.** `FdmInp.write_convolution()` creates a multiple-site convolution input with weights and shifts. `E_step_conv` sets the output spacing, and `Per_atom` sets the intensity per absorbing atom. `FdmConv` selects `FdmConv2026` when it detects the November 5, 2026 revision line written by `Header`, and reads the absorption edge, convolution parameters, and shift. `FdmConv2016` reads standard output files.

### Examples and verification

- The 2026 examples are `FDrun.py` to launch the executable, `FDconv_sites.py` to generate convolution inputs, `FDplot_SD.py` to plot orbital projections, and `FDplot_SCF.py` to plot SCF total energy. The Japanese and English usage guides and API references were updated. [Usage guide](docs/en/usage.md) · [Script guide](docs/en/scripts.md)
- With the 2026 executable, Au f-orbital projections were checked against the output columns. A two-site Fe convolution was verified to use 0.25 eV output spacing and to produce half the summed intensity when `Per_atom` was enabled. Automatic selection for BAV revision dates from 2022 onward is limited to November 5, 2026.

## v0.0.1 (2026-11-22)

Bug-fix release for v0.0.0. Code rewritten during the class refactor was checked against the original SAE implementation, and reusable original code and comments were restored. Reading and plotting defects were fixed using the values and formats of actual files.

### Reading and writing fixes

- The BAV reader recognizes `FDMNES II program` and the September 1, 2016 header with a truncated year. When several cluster coordinate tables or crystal basis transformation matrices are present, it selects the last one, as SAE does.
- `FdmSd(..., format_year=None)` selects the 2016 or 2020 format from the SD column names. This reads the 2019 Cu output previously misclassified by its BAV revision year. The 2016 reader checks the column count against the SAE layout. For the 31-column magnetic format checked with 2021 and 2026 Ni output, it reads spin-up and spin-down orbital columns and the total columns `total` and `Int(total)` shared by both spins. The corresponding plotting commands accept an omitted `--year` or an explicit 2016 or 2020.
- `FdmInp` recognizes `File_out` and similar spellings as `Filout` and uses the last definition when `Filout`, `Absorber`, `Conv_out`, or `Calculation` is repeated. `get_calculation()` and `get_conv_out()` return filenames. Weights and shifts on a `Calculation` line are excluded from the filename.
- Reads `E_edge` and `Z` from raw XAS headers by field name. Headers, blank lines, and fixed widths for averaged XAS, spectra converted to photon energy, XYZ, and `fdmfile.txt` match the SAE formats.

### Structure processing and public API

- Consolidated crystal and molecule construction, FDMNES structure-section writing, and conversion for POSCAR output in `FdmStructure`. Moved `StructureConversion.fdm_to_atoms()` and `poscar_to_atoms()` to `FdmStructure`. For general-purpose reading equivalent to `other_to_atoms()`, use ASE's `ase.io.read()`.
- Removed `VaspPoscarFile`. `FDvasp2fdm.py` calls the external `vasp_util.vasp_poscar.VaspPoscar` directly. Restored the SAE positional argument and `--ipput` while continuing to accept `-i` and `--input`.
- Replaced `AnalyzeFdmLog(...).positions()` with the version-specific BAV readers' `get_atoms_index_j()` and `get_position()`. Consolidated their shared code and kept the existing public method names. Merged `FdmXyz.render()` and `FdmXyz.write()` into `fdmnes_util.xyz.Xyz`, which also reads standard XYZ.

### Plotting command compatibility fixes

- Restored the SAE panel arrangements, curves, legends, and Fermi-level lines in the XAS, LDOS, and PDOS examples. `fdLDOS.py` accepts a calculation input, site number, and orbital number and plots p-LDOS for site 1 by default. `fdLDOS_color.py` can combine shading of occupied states with stacked LDOS, TDOS, and XAS plots.
- With no inputs supplied, `fdLDOS0_specified.py` sums the five Pd6 sites and divides by six, following the original. `fdMulti_3.py` and `fdPDOS_XAS_av.py` use the original sample paths. In `fdPDOS_XAS_av.py`, the vertical Fermi-level line follows the selected energy reference.
- When no destination is specified, `FDplot_XASs.py` and `fdLDOSmulti.py` write EPS, PDF, and PNG, as SAE did. They reuse the same figure for all formats.
- `FDplot_XAS_LDOS.py` accepts a calculation input as a positional argument. If omitted, it uses the first job in `fdmfile.txt` or `read_pdb.inp` when `fdmfile.txt` is absent.

### Verification and known limitations

- Launched all 28 distributed scripts. The expected outputs or operations were verified for 26 scripts, and the two historical BUG versions were confirmed to exit without conversion. The Fe XYZ and convolution job files matched the originals from SAE byte for byte. Across three main XAS, LDOS, and PDOS commands, the eight compared panel layouts, ten curves, and Fermi-level positions matched. All 134 pytest tests passed, and Sphinx built the Japanese, English, and site root versions. See the [command audit](scripts/COMMAND_AUDIT.md) for command differences and verification scope.
- Automatic selection for BAV revisions from 2022 onward and the SCF history format observed in 2021 and 2026 output were unsupported. The single-value getters for `Absorber` and `Calculation` do not return multiple values from one block. See the [development handoff](FDMNES_CODEX_HANDOFF.ja.md) for details.
- Updated the Japanese and English API references and script descriptions. Removed the old `.PROGRESS/` work records from Git tracking.

## v0.0.0 (2026-11-21)

Initial release. Reorganized the FDMNES programs from the Structural Analysis Environment (SAE) as a class library and editable examples for Python 3.10 and later.

- `FdmInp` and `Fdmfile` manage calculation inputs and job lists. Separate classes handle BAV, SD, raw XAS, and convolved XAS files. BAV and SD have separate 2016 and 2020 readers, and the SD format is selected explicitly.
- Consolidated energy conversions relative to the XAS edge or Fermi level, averaging of XAS and PDOS across calculations, and plotting of XAS, LDOS, and PDOS. Added comparison with experimental spectra from Athena and generation of site-specific convolution inputs.
- Included examples for converting between CIF, PDB, XYZ, VASP POSCAR, and FDMNES structures. Reading VASP POSCAR uses the separate `vasp_util` package. ASE is used to read CIF and write POSCAR.
- Included 28 editable examples corresponding to SAE's `FD*` and `fd*` scripts. `fdmnes_util install script` copies them to the working directory. The [command audit](scripts/COMMAND_AUDIT.md) records which options and outputs from the original scripts were reproduced.
- Provided Japanese and English usage guides, script examples, handwritten API references, and Sphinx-generated API documentation. [English README](README.md)

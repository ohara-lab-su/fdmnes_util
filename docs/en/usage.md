# Installation and usage

Python 3.10 or newer is required. Readers and numerical analysis use NumPy. Plotting requires Matplotlib, ASE-backed conversions require ASE, and POSCAR reading requires the external `vasp-util` package.

```console
python -m pip install 'fdmnes-util[plot]'
```

To install from a checkout, run the following at the repository root. Use `.[plot,structure]` if you also need structure conversion.

```console
python -m pip install '.[plot]'
```

`fdmnes_util install` and `fdmnes_util install script` both copy all scripts to the current directory. `fdmnes_util install FDplot_XAS` copies only `FDplot_XAS.py`. `fdmnes_util install list` prints one script name and description per line. Use the script name without `.py`. Existing files are skipped unless you pass `--force`. `--directory` allows an existing alternate destination.

```console
mkdir -p analysis
fdmnes_util install script --directory analysis
cd analysis
python FDplot_XAS.py --help
```

Place the calculation outputs in your analysis directory. Install FDMNES separately to run the calculations. Many samples resolve output names using `Filout` from the input. If you omit `-i` in scripts such as `FDplot_XAS.py`, they use the first job listed in `fdmfile.txt`, falling back to `read_pdb.inp` in the working directory.

## Run a calculation from Python

Place your manually prepared `Cu_inp.txt` in the current directory and run these commands there. Install the FDMNES executable separately and make it available as `fdmnes`.

```console
fdmnes_util install FDrun
python FDrun.py Cu_inp.txt
```

You can run the same input from Python.

```python
from fdmnes_util.fdm_run import FdmRun

FdmRun().run("Cu_inp.txt")
```

`FdmRun()` uses `fdmnes`. Pass an executable path to use a different binary. If you specify an input, the runner creates or replaces `fdmfile.txt` in the working directory with that single entry and leaves the file in place after execution. With no input argument, both `FDrun.py` and `run()` use the existing `fdmfile.txt` as written. A missing input or required job list raises an error before launch.

The working directory defaults to the current directory. FDMNES writes calculation outputs according to `Filout`. Standard output appears on screen during execution and is also saved to `fdmnes-*.log` in the working directory.

Prepare inputs for different materials, structures, or stoichiometries and use Python to choose which ones to run and in what order. For example, `FdmRun().run_inputs(["Cu_inp.txt", "Cu2O_inp.txt", "CuO_inp.txt"], directory=".")` launches FDMNES once for each input. Give each input a distinct `Filout` to keep its results separate.

## Build and update calculation inputs

To create an input from scratch, start with `model = FdmInp(None, format_year=2026)`. `save()` automatically adds the terminating `End` if it is missing. Use `FdmInp.from_text(text)` when you already have the FDMNES input text as a string.

Pass the cell parameters and atom rows to `set_structure()` when building the structure in Python. To start from a POSCAR, call `FdmInp.from_poscar("POSCAR")`. It uses `vasp_util` to read the structure and `FdmStructure` to render the FDMNES block. The example below opens a saved input and updates its calculation settings.

```python
from fdmnes_util.fdm_inp import FdmInp
from fdmnes_util.fdm_run import FdmRun

model = FdmInp("cu.inp", format_year=2026)
model.set_filout("Cu_radius_scan")
model.set_range(-2, 0.2, 5, 0.5, 10, 1, 40)
model.set_radius(4.0, (15, 3.5), (30, 3.0))
model.set_green()
model.set_convolution()
job = model.save("cu_radius.inp")
FdmRun().run(job, timeout=120)
```

For variable energy spacing, pass the starting energy to `set_range()`, followed by successive step and interval-end pairs. The first argument to `set_radius()` is the radius in Å. Additional pairs specify a transition energy in eV and the radius above that energy. FDMNES interprets the calculation settings. Pass `overwrite=True` to replace an existing file.

`run_inputs()` returns a list of `subprocess.CompletedProcess` results in execution order. Each launch uses a one-entry job list. Resolve relative input and resource paths from the calculation directory. The timeout applies to the batch.

### Build and run a calculation from a rutile TiO₂ POSCAR

Use the repository's [input example](https://github.com/ohara-lab-su/fdmnes_util/blob/main/example/make_input.py) and [runner example](https://github.com/ohara-lab-su/fdmnes_util/blob/main/example/run_fdmnes.py). Install `vasp-util` and place `rutile-TiO2_Meagher-Lager-1979_25C.vasp` beside the two scripts. To use a different POSCAR, change `structure` in `make_input.py`. To generate the input for inspection, run these commands from the repository root.

```console
cd example
./make_input.py
```

`make_input.py` reads the structure with `FdmInp.from_poscar()`, selects Ti with `set_z_absorber(22)`, sets the K edge with `set_edge("K")`, and saves `rutile_TiO2_TiK_R6A.inp`. Set the cluster radius in `radius`. The script overwrites an existing `.inp` with the same name using the current settings. To select an individual absorbing site, pass its one-based `Crystal` atom row to `set_absorber()` in place of the element selection. Uncomment `# inp.set_quadrupole()` to include quadrupole contributions. The script uses the same format for optional settings such as SCF, polarization, density of states, and broadening. [FdmInp reference](manual_reference.md)

Put the FDMNES executable on PATH as `fdmnes` or set `executable` in `run_fdmnes.py` to its path. To launch the calculation, run this command from `example/`.

```console
./run_fdmnes.py
```

`run_fdmnes.py` calls `make_input()` to regenerate the input, displays the returned path, and passes that path to `FdmRun`. Changing the radius or output prefix automatically selects the file created with the new settings.

To use a saved `.inp`, comment out `input_file = make_input()` in `run_fdmnes.py`. Uncomment the `input_file = directory / "rutile_TiO2_TiK_R6A.inp"` line below it and set the filename you want to run. This mode skips input generation.

The runner uses its own directory as the working directory. `FdmRun` creates or updates `fdmfile.txt` with the single input and copies standard output to the screen and `fdmnes-*.log`.

### Guide examples

```console
python FDmanual_examples.py all --directory manual_calculations
python FDmanual_examples.py poscar --poscar POSCAR --directory poscar_calculation
```

`all` runs the guide's fcc copper crystal, the magnetite first-calculation example, and the FeO₆ molecule example in order. The FeO₆ model uses a short Fe K-edge calculation. Use `--write-only` to generate inputs.

## Preview the documentation locally

Run these commands at the repository root. The generated site is in `docs/_build/html/`.

```console
python -m pip install . -r docs/requirements.txt
bash docs/build.sh
python -m http.server 8000 --directory docs/_build/html
```

Open `http://localhost:8000/` in your browser. The English edition is at `/en/` and the Japanese edition is at `/ja/`.

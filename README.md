<!-- TRANSLATIONS:START (managed by bin/translate) -->
**Languages:** **EN** · [IT](README.it.md) · [日本語](README.ja.md) · [FR](README.fr.md) · [中文](README.zh.md)
<!-- TRANSLATIONS:END -->

# pygemc

Use `pygemc` to describe an experiment in Python, preview its geometry and explore the results of a
[GEMC](https://github.com/gemc/src) simulation. For example, you can move a detector, check its new
position in 3D and compare the energy deposited there before and after the move.

If you are new to GEMC, [try a notebook](https://gemc.github.io/home/#try-gemc-in-your-browser) or
[build your first detector](https://gemc.github.io/home/documentation/quickstart/).

You can prepare geometry and plot CSV or ROOT data with `pygemc` alone. To run the simulation locally,
[install the GEMC executable](https://gemc.github.io/home/installation/) as well.

The package is installed with pip or as part of the GEMC source build. It also ships preinstalled in the GEMC
Docker images on [Docker Hub](https://hub.docker.com/r/gemc/gemc) (and `ghcr.io/gemc/src`).

## Installation

For a simulation, follow the [PyPI instructions](#stable-pypi-install-latest) below. If you are
developing `pygemc`, use an editable install from the repository root in a virtual environment.

```shell
python -m pip install -e ".[dev]"
```

See [Tests](#tests) to check your development environment.

### Stable PyPI Install (`latest`)

Use Python 3.10-3.15 in a virtual environment for direct `pip` installs. Python 3.15 support is
upcoming in the next release; `pymeshlab` is available through the optional `mesh` extra.
On macOS with Homebrew, install and select Python 3.14 explicitly:

```shell
brew install python@3.14
/opt/homebrew/bin/python3.14 -m venv ~/venv/pygemc
source ~/venv/pygemc/bin/activate
python -m pip install --upgrade pip
```

Install [`pygemc` from PyPI](https://pypi.org/project/pygemc/) with:

```shell
python -m pip install pygemc
```
Optional ROOT-file analysis dependencies:

```shell
python -m pip install "pygemc[root]"
```


Upcoming in the next release: install mesh repair tools and robust boolean previews with:

```shell
python -m pip install "pygemc[mesh]"
```

This extra requires a `pymeshlab` distribution compatible with your Python version and platform.
If none is available for Python 3.15, use a separate compatible environment, such as Python 3.14,
for mesh work. Without the extra, `gemc-cure-mesh` and `gemc-remove-holes` report the missing dependency;
boolean previews warn and use the less reliable VTK fallback. Core geometry and analysis remain available.

### Install with GEMC

Upcoming in the next release: pygemc manages the Python environments for GEMC and CLAS12 systems.
Its Meson subproject selects Python 3.10-3.15, creates the build environment, and registers the
install hook that installs pygemc and its dependencies under `<prefix>/python_env`.
Both consumers use the exported build interpreter.

After adding `<prefix>/bin` and `<prefix>/python_env/bin` to `PATH`, GEMC and the Python tools are available:

```shell
gemc -v
gemc-system-template --help
gemc-sqlite --help
gemc-analyzer --help
```

<br/>

## Quickstart

Create a target and a detector behind it. Run these commands in a directory where you want to keep
the example.

```shell
gemc-system-template -s counter
cd counter
./counter.py
```

The generated system contains:

| File           | Purpose                                      |
| -------------- | -------------------------------------------- |
| `counter.py`   | Main geometry-builder script                 |
| `geometry.py`  | Example volumes, including a flux detector   |
| `materials.py` | Example methane-gas material                 |
| `counter.yaml` | GEMC steering card                           |
| `README.md`    | Placeholder notes for the generated detector |

Run with PyVista visualization:

```shell
./counter.py -pv
```

Export a VTK.js scene:

```shell
./counter.py -pvvtk counter -pvz 0.25
```

Use a light flat background for documentation exports:

```shell
./counter.py -pvvtk counter -pvbg "0.92 0.92 0.98" -pvbgt none
```

Run the generated simulation with GEMC when the compiled `gemc` executable is available:

```shell
gemc counter.yaml
```

Analyze output:

```shell
gemc-analyzer counter_t0_digitized.csv totEdep --bins 50
```

The quantities available to plot are the numeric columns of the loaded file, so they are only known after the
data is read — they do not appear in `--help`. Run the analyzer with just a file name to print the summary,
including row and event counts where available, plus the `plottable <stream>: ...` list for each stream.
The explicit `--list` option prints the same summary:

```shell
gemc-analyzer counter_t0_digitized.csv
gemc-analyzer counter_t0_digitized.csv --list
```

Upcoming in the next release: true-information CSV files containing `pid`, `opid`, and the current and original
momentum components expose `delta_p`, `delta_theta`, and `delta_phi`. Only rows whose `pid` matches `opid` enter
these plots; `delta_phi` is wrapped to the interval [-pi, pi]. Select one particle species with `--pid`, for
example `gemc-analyzer hits_true_info.csv delta_p --pid 11`.

<br/>

# Geometry API

Typical geometry scripts create a configuration and publish volumes/materials to it:

```python
from pygemc import GMaterial, GVolume, autogeometry

cfg = autogeometry("examples", "counter")

gas = GMaterial("methaneGas")
gas.description = "methane gas CH4 0.000667 g/cm3"
gas.density = 0.000667
gas.addNAtoms("C", 1)
gas.addNAtoms("H", 4)
gas.publish(cfg)

flux = GVolume("flux_box")
flux.description = "air flux box"
flux.make_box(40.0, 40.0, 2.0)
flux.set_position(0, 0, 100)
flux.material = "G4_AIR"
flux.color = "3399FF"
flux.style = 1
flux.digitization = "flux"
flux.set_identifier("box", 2)
flux.publish(cfg)
```

## Features

- Python classes for GEMC geometry and material databases
- `GVolume` helpers for common Geant4 solids such as boxes, tubes, cones, and trapezoids
- `GVolume.g4placement_type` to select the `G4Transform3D` active or passive constructor
- `GMaterial` helpers for chemical formulas, fractional-mass mixtures, and optical/scintillation properties
- `GConfiguration` run, variation, factory, SQLite, ASCII, and PyVista configuration handling
- `autogeometry()` convenience setup for detector scripts
- SQLite and ASCII database output
- PyVista rendering, interactive Qt display, and VTK.js `.vtksz` export for geometry inspection and documentation
- `gemc-system-template` CLI for generating ready-to-run detector systems
- Python code snippets for supported Geant4 solid constructors
- `gemc-sqlite` CLI for creating and inspecting GEMC SQLite database files
- `gemc-cure-mesh` CLI for simplifying and repairing CAD meshes (STL/PLY/OBJ) for Geant4 tessellated solids
- `gemc-analyzer` CLI for summarizing and plotting GEMC CSV or ROOT output
- Unit conversion helpers for length, angle, time, and energy strings
- Pytest suite that does not require a compiled `gemc` binary

<br/>

## Placement convention

`GVolume.g4placement_type` selects which Geant4 placement convention GEMC should use for a volume:

| Value     | Meaning                                                                                  |
| --------- | ---------------------------------------------------------------------------------------- |
| `active`  | Default; uses `G4Transform3D(rotation, translation)`                                     |
| `passive` | Uses `G4PVPlacement(rotation, translation, ...)`, matching GEMC2/clas12Tags conventions |

Most new GEMC3 geometry can use the default `active` convention. Detector systems ported from GEMC2 that rely on
frame rotations should set:

```python
gvolume.g4placement_type = "passive"
```

This field is written to SQLite geometry databases. Existing SQLite databases are upgraded with the missing
column when a geometry script publishes new rows.

CAD placements can be published through the same configuration (upcoming in the next release):

```python
from pygemc import build_cad

build_cad(cfg, "cad/cad_default.gxml", cad_dir="stls", passive=True)
build_cad(cfg, "stls/cad__default.yaml", passive=True)
```

The helper accepts GXML, YAML, JSON, or Python placement mappings and uses the configuration's current
system, variation, run, and output format. It preserves existing banks. Mesh paths and scales, `copyOf`
placements, materials, optical skins, and readout fields use the same handling as `gemc-sqlite -cad`.
Use `passive=True` for GEMC2 frame rotations. `defaults` supplies shared volume fields and
`material_aliases` maps source material names to runtime names. Detector-specific placement calculations
remain in the detector scripts and can pass their results as a list of mappings.

Common command-line options accepted by geometry scripts:

| Option                       | Purpose                                                                        |
|------------------------------|--------------------------------------------------------------------------------|
| `-f`, `--factory`            | Select `sqlite` or `ascii` output                                              |
| `-v`, `--variation`          | Select the geometry variation                                                  |
| `-r`, `--run`                | Select the run number                                                          |
| `-sql`, `--dbhost`           | Select the SQLite file path                                                    |
| `-pv`                        | Show a PyVista window                                                          |
| `-pvb`                       | Show a PyVistaQt background plotter                                            |
| `-pvvtk`                     | Export a VTK.js `.vtksz` scene                                                 |
| `-pvz`                       | Set the VTK.js export zoom                                                     |
| `--pyvista-variation NAME`   | Render only one variation in PyVista; defaults to the first rendered variation |
| `--pyvista-fast`             | Batch PyVista volumes into fewer actors for faster large-geometry rendering    |
| `--no-pyvista-fast`          | Disable automatic PyVista batching                                             |
| `--pyvista-fast-threshold N` | Auto-enable PyVista batching above `N` rendered volumes                        |
| `-pvbg`                      | Set the PyVista background color as a name, hex string, or `r g b` triple      |
| `-pvbgt`                     | Set the optional PyVista top gradient color; use `none` for a flat background  |
| `--read-yaml`                | Read `g4camera` direction and `g4view.background` settings from a GEMC YAML    |

## PyVista Visualization

PyVista support is central to `pygemc`: geometry scripts can display the detector as they build it,
open an interactive Qt viewer, or export a `.vtksz` scene that can be published in documentation.

<table>
  <tr>
    <td>
      <a href="https://gemc.github.io/home/assets/vtkjs-viewer.html?fileURL=/home/assets/images/examples/b1/b1.vtksz"
         target="_blank" rel="noopener noreferrer">
        <img src="https://gemc.github.io/home/assets/images/examples/b1/gemc_view.png"
             alt="B1 PyVista" width="180"><br>
        B1
      </a>
    </td>
    <td>
      <a href="https://gemc.github.io/home/assets/vtkjs-viewer.html?fileURL=/home/assets/images/examples/b2/b2.vtksz"
         target="_blank" rel="noopener noreferrer">
        <img src="https://gemc.github.io/home/assets/images/examples/b2/gemc_view.png"
             alt="B2 PyVista" width="180"><br>
        B2
      </a>
    </td>
  </tr>
  <tr>
    <td>
      <a href="https://gemc.github.io/home/assets/vtkjs-viewer.html?fileURL=/home/assets/images/examples/materials/material.vtksz"
         target="_blank" rel="noopener noreferrer">
        <img src="https://gemc.github.io/home/assets/images/examples/materials/gemc_view.png"
             alt="Materials PyVista" width="180"><br>
        Materials
      </a>
    </td>
    <td>
      <a href="https://gemc.github.io/home/assets/vtkjs-viewer.html?fileURL=/home/assets/images/examples/scintillator_barrel/scintillator_barrel.vtksz"
         target="_blank" rel="noopener noreferrer">
        <img src="https://gemc.github.io/home/assets/images/examples/scintillator_barrel/gemc_view.png"
             alt="Scintillator Barrel PyVista" width="180"><br>
        Scintillator Barrel
      </a>
    </td>
  </tr>
</table>

Open the linked interactive PyVista scenes generated from the GEMC examples.

GitHub README pages cannot embed `.vtksz` files directly, so the preview image links to the hosted VTK.js viewer.

## Command-Line Tools

<table>
  <thead>
    <tr>
      <th>Command</th>
      <th>What it does</th>
    </tr>
  </thead>
  <tbody>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-system-template -s counter</code></td>
      <td>Generate a detector skeleton named <code>counter</code>.</td>
    </tr>
    <tr>
      <td><code>gemc-system-template -sl</code></td>
      <td>List supported Geant4 solid snippets.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-system-template -gv G4Box</code></td>
      <td>Print a volume-construction snippet for a <code>G4Box</code>.</td>
    </tr>
    <tr>
      <td><code>gemc-system-template -gv G4Tubs -write_to geometry.py -geo_sub build_tube</code></td>
      <td>Write a <code>G4Tubs</code> snippet to <code>geometry.py</code>.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-sqlite -n mydetector.sqlite</code></td>
      <td>Create a new SQLite database with the GEMC geometry and materials schema.</td>
    </tr>
    <tr>
      <td><code>gemc-sqlite -sql mydetector.sqlite -sv</code></td>
      <td>Open an existing database and list its volumes.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-sqlite -sql mydetector.sqlite -sm</code></td>
      <td>Open an existing database and list its materials.</td>
    </tr>
    <tr>
      <td>
        <code>gemc-sqlite -sql mydetector.sqlite -sv -ef examples -vf default -sf counter -rf 1</code>
      </td>
      <td>Filter listed volumes by experiment, variation, system, and run number.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-cure-mesh organ.stl -o organ.stl -f 15000</code></td>
      <td>Simplify and repair a CAD mesh (decimate to ~15k facets, weld, close holes, reorient) for Geant4.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-analyzer counter_t0_digitized.csv</code></td>
      <td>Summarize a GEMC CSV output file and list the plottable quantities per stream.</td>
    </tr>
    <tr>
      <td><code>gemc-analyzer counter_t0_digitized.csv totEdep --bins 50</code></td>
      <td>Plot a digitized variable with 50 bins.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td>
        <code>
          gemc-analyzer counter_t0_true_info.csv --plot yvsx --xlim -20 20 --ylim -20 20
        </code>
      </td>
      <td>Plot true hit positions in the y-vs-x plane.</td>
    </tr>
    <tr>
      <td><code>gemc-analyzer out.root E --detector flux --save energy.png</code></td>
      <td>Save a ROOT-based analyzer figure without opening a GUI.</td>
    </tr>
  </tbody>
</table>

## Tests

[![Tests][tests-badge]][tests]
[![Python][python-badge]][pyproject]
[![PyPI][pypi-badge]][pypi]
[![License: Apache-2.0][license-badge]][license]
[![GEMC documentation][docs-badge]][docs]
[![Docker Pulls][dockerhub-badge]][dockerhub]

Install the package in editable mode (the `dev` install mode) with its development dependencies (`pytest`,
`pytest-cov`, `ruff`). The editable install also makes `pytest` import the in-tree `src/pygemc` sources instead
of a previously installed PyPI wheel, which would otherwise shadow them and break test collection:

```shell
python -m pip install -e ".[dev]"
```

Then run the standalone Python tests:

```shell
pytest
pytest tests/test_analyzer.py
pytest tests/test_cli.py
pytest tests/test_gconfiguration_yaml.py
pytest tests/test_geometry.py
pytest -v
pytest -k "sqlite"
```

The tests cover analyzer plotting, CLI behavior, YAML-driven PyVista configuration, and geometry database
generation. They intentionally do not require Geant4 or a compiled `gemc` executable; full simulation tests live
in the parent GEMC Meson build.

## Project Layout

| Path                   | Purpose                                                                   |
| ---------------------- | ------------------------------------------------------------------------- |
| `src/pygemc/api/`      | Geometry, materials, units, SQLite output, PyVista support, and templates |
| `src/pygemc/analyzer/` | CSV/ROOT readers, plotting, and analyzer CLI                              |
| `tests/`               | Standalone pytest suite                                                   |
| `.github/workflows/`   | CI, release, PyPI publication, and GEMC integration workflows            |
| `releases/`            | Release notes                                                             |
| `pyproject.toml`       | Python packaging metadata and console scripts                             |
| `meson.build`          | Meson subproject integration used by GEMC                                 |

## Documentation

- [CI workflow guide](.github/workflows/README.md)
- [GEMC homepage](https://gemc.github.io/home/)
- [Python API overview](https://gemc.github.io/home/documentation/api/pyvista_api.html)
- [Quickstart](https://gemc.github.io/home/documentation/quickstart/)
- [Examples](https://gemc.github.io/home/examples/)
- [GEMC source repository](https://github.com/gemc/src)
- [CLAS12 GEMC systems repository](https://github.com/gemc/clas12-systems)
- [Documentation website repository](https://github.com/gemc/home)
- [GEMC2 / CLAS12 repository](https://github.com/gemc/clas12Tags)

## Contributing

Keep patches focused and run the relevant pytest targets before opening a pull request. If a change affects the integrated GEMC build, also run the parent repository Meson tests for the affected examples or modules.

## License

`pygemc` is licensed under the [Apache License, Version 2.0](LICENSE) — the same license used by the main GEMC
source repository. See [`NOTICE`](NOTICE) for attribution.

[tests]: https://github.com/gemc/pygemc/actions/workflows/pygemc_tests.yml
[tests-badge]: https://github.com/gemc/pygemc/actions/workflows/pygemc_tests.yml/badge.svg
[python-badge]: https://img.shields.io/badge/python-3.10%E2%80%933.15-blue.svg
[pypi]: https://pypi.org/project/pygemc/
[pypi-badge]: https://img.shields.io/pypi/v/pygemc.svg?cacheSeconds=300
[license]: LICENSE
[license-badge]: https://img.shields.io/badge/license-Apache--2.0-blue.svg
[docs]: https://gemc.github.io/home/
[docs-badge]: https://img.shields.io/badge/docs-gemc.github.io-blue.svg
[pyproject]: pyproject.toml
[dockerhub]: https://hub.docker.com/r/gemc/gemc
[dockerhub-badge]: https://img.shields.io/docker/pulls/gemc/gemc.svg

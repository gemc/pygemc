<!-- TRANSLATIONS:START (managed by bin/translate) -->
**Languages:** [EN](README.md) · [IT](README.it.md) · [日本語](README.ja.md) · **FR** · [中文](README.zh.md)
<!-- TRANSLATIONS:END -->

# pygemc

[![Tests][tests-badge]][tests]
[![Python][python-badge]][pyproject]
[![PyPI][pypi-badge]][pypi]
[![Licence : Apache-2.0][license-badge]][license]
[![Documentation GEMC][docs-badge]][docs]
[![Téléchargements Docker][dockerhub-badge]][dockerhub]

`pygemc` est l'API Python utilisée par [GEMC](https://github.com/gemc/src) pour définir la géométrie des
détecteurs, les matériaux, les propriétés optiques, les miroirs et des procédures légères d'analyse des sorties.
Elle permet de créer des bases de données GEMC avec des scripts Python, de prévisualiser la géométrie
avec PyVista et d'inspecter les sorties CSV ou ROOT de GEMC sans écrire de C++.

Le paquet s'installe avec pip ou lors de la compilation des sources de GEMC. Il est également préinstallé dans les
images Docker de GEMC sur [Docker Hub](https://hub.docker.com/r/gemc/gemc) (et dans `ghcr.io/gemc/src`).

## Fonctionnalités

- Classes Python pour les bases de données de géométrie et de matériaux GEMC
- Utilitaires `GVolume` pour les solides Geant4 courants : boîtes, tubes, cônes et trapézoïdes
- `GVolume.g4placement_type` pour sélectionner le constructeur `G4Transform3D` actif ou passif
- Utilitaires `GMaterial` pour les formules chimiques, les mélanges à fractions massiques et les propriétés optiques/de scintillation
- Gestion par `GConfiguration` du run, de la variation, de la fabrique et des paramètres SQLite, ASCII et PyVista
- Fonction `autogeometry()` pour simplifier la configuration des scripts de détecteurs
- Génération de bases de données SQLite et ASCII
- Rendu PyVista, affichage Qt interactif et export VTK.js `.vtksz` pour inspecter et documenter la géométrie
- CLI `gemc-system-template` pour générer des systèmes de détecteurs prêts à être exécutés
- Extraits de code Python pour les constructeurs de solides Geant4 pris en charge
- CLI `gemc-sqlite` pour créer et inspecter les fichiers de bases de données SQLite de GEMC
- CLI `gemc-cure-mesh` pour simplifier et réparer les maillages CAO (STL/PLY/OBJ) destinés aux solides tessellés de Geant4
- CLI `gemc-analyzer` pour résumer et représenter graphiquement les sorties CSV ou ROOT de GEMC
- Utilitaires de conversion d'unités pour les chaînes représentant des longueurs, des angles, des temps et des énergies
- Suite de tests Pytest ne nécessitant pas de binaire `gemc` compilé

<br/>

# Installation

pygemc propose deux modes d'installation ; choisissez celui qui correspond à vos besoins :

- **`latest`** — la version publiée sur PyPI. C'est le mode par défaut, adapté à la plupart des utilisateurs.
- **`dev`** — une installation en mode éditable de cette arborescence source, pour développer ou tester pygemc.

Sélectionnez le mode en choisissant la commande `pip` à exécuter dans votre environnement virtuel :

```shell
python -m pip install pygemc        # latest: the stable release from PyPI
python -m pip install -e ".[dev]"   # dev: editable checkout, run from the repository root
```

Les sections [Installation stable depuis PyPI](#stable-pypi-install-latest) et [Tests](#tests)
détaillent ces deux procédures.

## Installation stable depuis PyPI (`latest`)

Utilisez Python 3.10-3.15 dans un environnement virtuel pour les installations directes via `pip`.
La prise en charge de Python 3.15 est prévue dans la prochaine version ; `pymeshlab` reste obligatoire.
Sur macOS avec Homebrew, installez et sélectionnez explicitement Python 3.14 :

```shell
brew install python@3.14
/opt/homebrew/bin/python3.14 -m venv ~/venv/pygemc
source ~/venv/pygemc/bin/activate
python -m pip install --upgrade pip
```

Installez [`pygemc` depuis PyPI](https://pypi.org/project/pygemc/) avec :

```shell
python -m pip install pygemc
```
Dépendances facultatives pour l'analyse des fichiers ROOT :

```shell
python -m pip install "pygemc[root]"
```


## Installation avec GEMC

Prévu dans la prochaine version : pygemc gère les environnements Python de GEMC et des systèmes CLAS12.
Son sous-projet Meson sélectionne Python 3.10-3.15, crée l'environnement de compilation et enregistre le
mécanisme d'installation qui installe pygemc et ses dépendances sous `<prefix>/python_env`.
Les deux projets utilisateurs emploient l'interpréteur de compilation ainsi mis à disposition.

Après ajout de `<prefix>/bin` et `<prefix>/python_env/bin` à `PATH`, GEMC et les outils Python sont disponibles :

```shell
gemc -v
gemc-system-template --help
gemc-sqlite --help
gemc-analyzer --help
```

<br/>

# Démarrage rapide

Créez un modèle de détecteur :

```shell
gemc-system-template -s counter
cd counter
./counter.py
```

Le système généré contient :

| Fichier        | Rôle                                             |
| -------------- | -------------------------------------------- |
| `counter.py`   | Script principal de construction de la géométrie  |
| `geometry.py`  | Exemples de volumes, dont un détecteur de flux    |
| `materials.py` | Exemple de matériau : méthane gazeux             |
| `counter.yaml` | Carte de pilotage GEMC                           |
| `README.md`    | Notes provisoires pour le détecteur généré       |

Exécutez avec la visualisation PyVista :

```shell
./counter.py -pv
```

Exportez une scène VTK.js :

```shell
./counter.py -pvvtk counter -pvz 0.25
```

Utilisez un arrière-plan clair et uni pour les exports destinés à la documentation :

```shell
./counter.py -pvvtk counter -pvbg "0.92 0.92 0.98" -pvbgt none
```

Exécutez la simulation générée avec GEMC lorsque l'exécutable `gemc` compilé est disponible :

```shell
gemc counter.yaml
```

Analysez la sortie :

```shell
gemc-analyzer counter_t0_digitized.csv totEdep --bins 50
```

Les grandeurs pouvant être tracées sont les colonnes numériques du fichier chargé ; elles ne sont donc connues
qu'après lecture des données et n'apparaissent pas dans `--help`. Exécutez l'analyseur avec un nom de fichier seul
pour afficher le résumé, qui inclut les nombres de lignes et d'événements disponibles, ainsi que la liste
`plottable <stream>: ...` pour chaque flux. L'option explicite `--list` affiche le même résumé :

```shell
gemc-analyzer counter_t0_digitized.csv
gemc-analyzer counter_t0_digitized.csv --list
```

Prévu dans la prochaine version : les fichiers CSV d'informations de vérité contenant `pid`, `opid` et les
composantes actuelles et initiales de la quantité de mouvement donnent accès à `delta_p`, `delta_theta` et
`delta_phi`. Seules les lignes dont `pid` correspond à `opid` sont incluses dans ces tracés ; `delta_phi` est
ramené modulo 2π dans l'intervalle [-pi, pi]. Sélectionnez une espèce de particules avec `--pid`, par exemple
`gemc-analyzer hits_true_info.csv delta_p --pid 11`.

<br/>

# API de géométrie

Les scripts de géométrie créent généralement une configuration et y publient des volumes et des matériaux :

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

## Convention de placement

`GVolume.g4placement_type` sélectionne la convention de placement Geant4 que GEMC doit utiliser pour un volume :

| Valeur    | Signification                                                                            |
| --------- | ---------------------------------------------------------------------------------------- |
| `active`  | Par défaut ; utilise `G4Transform3D(rotation, translation)`                              |
| `passive` | Utilise `G4PVPlacement(rotation, translation, ...)`, conformément aux conventions GEMC2/clas12Tags |

La plupart des nouvelles géométries GEMC3 peuvent utiliser la convention `active` par défaut. Les systèmes de
détecteurs portés depuis GEMC2 qui reposent sur des rotations de repère doivent définir :

```python
gvolume.g4placement_type = "passive"
```

Ce champ est enregistré dans les bases de données de géométrie SQLite. La colonne manquante est ajoutée aux
bases de données SQLite existantes lorsqu'un script de géométrie publie de nouvelles lignes.

Les placements CAO peuvent être publiés via la même configuration (prévu dans la prochaine version) :

```python
from pygemc import build_cad

build_cad(cfg, "cad/cad_default.gxml", cad_dir="stls", passive=True)
build_cad(cfg, "stls/cad__default.yaml", passive=True)
```

La fonction utilitaire accepte des descriptions de placement en GXML, YAML, JSON ou sous forme de mappages Python
et utilise le système, la variation, le run et le format de sortie courants de la configuration. Elle préserve
les banques existantes. Les chemins et facteurs d'échelle des maillages, les placements `copyOf`, les matériaux,
les surfaces optiques d'enveloppe et les champs de lecture des signaux sont traités comme par `gemc-sqlite -cad`.
Utilisez `passive=True` pour les rotations de repère de GEMC2. `defaults` fournit les champs communs aux volumes et
`material_aliases` associe les noms des matériaux sources aux noms utilisés à l'exécution. Les calculs de
placement propres à un détecteur restent dans ses scripts et peuvent fournir leurs résultats sous forme de
liste de mappages.

Options de ligne de commande courantes acceptées par les scripts de géométrie :

| Option                       | Rôle                                                                           |
|------------------------------|--------------------------------------------------------------------------------|
| `-f`, `--factory`            | Sélectionner la sortie `sqlite` ou `ascii`                                     |
| `-v`, `--variation`          | Sélectionner la variation de géométrie                                         |
| `-r`, `--run`                | Sélectionner le numéro de run                                                  |
| `-sql`, `--dbhost`           | Sélectionner le chemin du fichier SQLite                                       |
| `-pv`                        | Afficher une fenêtre PyVista                                                   |
| `-pvb`                       | Afficher une fenêtre de rendu PyVistaQt en arrière-plan                        |
| `-pvvtk`                     | Exporter une scène VTK.js `.vtksz`                                             |
| `-pvz`                       | Définir le zoom de l'export VTK.js                                             |
| `--pyvista-variation NAME`   | Afficher une seule variation dans PyVista ; par défaut, la première variation rendue |
| `--pyvista-fast`             | Regrouper les volumes PyVista dans moins d'acteurs pour accélérer le rendu des grandes géométries |
| `--no-pyvista-fast`          | Désactiver le regroupement automatique de PyVista                              |
| `--pyvista-fast-threshold N` | Activer automatiquement le regroupement PyVista au-delà de `N` volumes rendus  |
| `-pvbg`                      | Définir la couleur de fond PyVista par un nom, une chaîne hexadécimale ou un triplet `r g b` |
| `-pvbgt`                     | Définir la couleur supérieure facultative du dégradé PyVista ; utiliser `none` pour un fond uni |
| `--read-yaml`                | Lire la direction `g4camera` et les paramètres `g4view.background` dans un fichier YAML GEMC |

## Visualisation PyVista

La prise en charge de PyVista est au cœur de `pygemc` : les scripts de géométrie peuvent afficher le détecteur
pendant sa construction, ouvrir une visionneuse Qt interactive ou exporter une scène `.vtksz` publiable
dans la documentation.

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
        Matériaux
      </a>
    </td>
    <td>
      <a href="https://gemc.github.io/home/assets/vtkjs-viewer.html?fileURL=/home/assets/images/examples/scintillator_barrel/scintillator_barrel.vtksz"
         target="_blank" rel="noopener noreferrer">
        <img src="https://gemc.github.io/home/assets/images/examples/scintillator_barrel/gemc_view.png"
             alt="Scintillator Barrel PyVista" width="180"><br>
        Tonneau de scintillateurs
      </a>
    </td>
  </tr>
</table>

Ouvrez les liens vers les scènes PyVista interactives générées à partir des exemples GEMC.

Les pages README de GitHub ne peuvent pas intégrer directement les fichiers `.vtksz` ; l'image de
prévisualisation renvoie donc vers la visionneuse VTK.js hébergée.

## Outils en ligne de commande

<table>
  <thead>
    <tr>
      <th>Commande</th>
      <th>Fonction</th>
    </tr>
  </thead>
  <tbody>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-system-template -s counter</code></td>
      <td>Générer un squelette de détecteur nommé <code>counter</code>.</td>
    </tr>
    <tr>
      <td><code>gemc-system-template -sl</code></td>
      <td>Lister les extraits de code pour les solides Geant4 pris en charge.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-system-template -gv G4Box</code></td>
      <td>Afficher un extrait de code de construction de volume pour un <code>G4Box</code>.</td>
    </tr>
    <tr>
      <td><code>gemc-system-template -gv G4Tubs -write_to geometry.py -geo_sub build_tube</code></td>
      <td>Écrire un extrait de code <code>G4Tubs</code> dans <code>geometry.py</code>.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-sqlite -n mydetector.sqlite</code></td>
      <td>Créer une base de données SQLite avec le schéma de géométrie et de matériaux GEMC.</td>
    </tr>
    <tr>
      <td><code>gemc-sqlite -sql mydetector.sqlite -sv</code></td>
      <td>Ouvrir une base de données existante et lister ses volumes.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-sqlite -sql mydetector.sqlite -sm</code></td>
      <td>Ouvrir une base de données existante et lister ses matériaux.</td>
    </tr>
    <tr>
      <td>
        <code>gemc-sqlite -sql mydetector.sqlite -sv -ef examples -vf default -sf counter -rf 1</code>
      </td>
      <td>Filtrer les volumes listés par expérience, variation, système et numéro de run.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-cure-mesh organ.stl -o organ.stl -f 15000</code></td>
      <td>Simplifier et réparer un maillage CAO pour Geant4 (réduire à environ 15 000 facettes,
      souder les sommets, boucher les trous, réorienter).</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-analyzer counter_t0_digitized.csv</code></td>
      <td>Résumer un fichier de sortie CSV de GEMC et lister les grandeurs pouvant être tracées par flux.</td>
    </tr>
    <tr>
      <td><code>gemc-analyzer counter_t0_digitized.csv totEdep --bins 50</code></td>
      <td>Tracer une variable numérisée avec 50 classes d'histogramme.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td>
        <code>
          gemc-analyzer counter_t0_true_info.csv --plot yvsx --xlim -20 20 --ylim -20 20
        </code>
      </td>
      <td>Tracer les positions de vérité des impacts, y en fonction de x.</td>
    </tr>
    <tr>
      <td><code>gemc-analyzer out.root E --detector flux --save energy.png</code></td>
      <td>Enregistrer une figure de l'analyseur à partir de données ROOT sans ouvrir d'interface graphique.</td>
    </tr>
  </tbody>
</table>

## Tests

Installez le paquet en mode éditable (mode d'installation `dev`) avec ses dépendances de développement (`pytest`,
`pytest-cov`, `ruff`). Cette installation permet aussi à `pytest` d'importer les sources locales `src/pygemc`
plutôt qu'un paquet wheel PyPI déjà installé, qui masquerait ces sources et empêcherait la collecte des tests :

```shell
python -m pip install -e ".[dev]"
```

Exécutez ensuite les tests Python autonomes :

```shell
pytest
pytest tests/test_analyzer.py
pytest tests/test_cli.py
pytest tests/test_gconfiguration_yaml.py
pytest tests/test_geometry.py
pytest -v
pytest -k "sqlite"
```

Les tests couvrent les tracés de l'analyseur, le comportement des CLI, la configuration PyVista pilotée par YAML
et la génération des bases de données de géométrie. Ils sont conçus pour ne nécessiter ni Geant4 ni exécutable
`gemc` compilé ; les tests de simulation complets font partie du système de compilation Meson parent de GEMC.

## Organisation du projet

| Chemin                 | Rôle                                                                      |
| ---------------------- | ------------------------------------------------------------------------- |
| `src/pygemc/api/`      | Géométrie, matériaux, unités, sortie SQLite, prise en charge de PyVista et modèles |
| `src/pygemc/analyzer/` | Lecteurs CSV/ROOT, tracés et CLI de l'analyseur                            |
| `tests/`               | Suite pytest autonome                                                     |
| `.github/workflows/`   | Workflows de CI, de publication des versions, de publication sur PyPI et d'intégration GEMC |
| `releases/`            | Notes de version                                                          |
| `pyproject.toml`       | Métadonnées de distribution Python et scripts de console                  |
| `meson.build`          | Intégration du sous-projet Meson utilisée par GEMC                         |

## Documentation

- [Guide des workflows de CI](.github/workflows/README.md)
- [Page d'accueil de GEMC](https://gemc.github.io/home/)
- [Présentation de l'API Python](https://gemc.github.io/home/documentation/api/pyvista_api.html)
- [Démarrage rapide](https://gemc.github.io/home/documentation/quickstart/)
- [Exemples](https://gemc.github.io/home/examples/)
- [Dépôt des sources de GEMC](https://github.com/gemc/src)
- [Dépôt des systèmes GEMC pour CLAS12](https://github.com/gemc/clas12-systems)
- [Dépôt du site de documentation](https://github.com/gemc/home)
- [Dépôt GEMC2 / CLAS12](https://github.com/gemc/clas12Tags)

## Contribuer

Limitez chaque correctif à un objectif précis et exécutez les cibles pytest pertinentes avant d'ouvrir une
pull request. Si une modification affecte la compilation intégrée de GEMC, exécutez également les tests Meson
du dépôt parent pour les exemples ou modules concernés.

## Licence

`pygemc` est distribué sous la [licence Apache, version 2.0](LICENSE), comme le dépôt principal des sources
de GEMC. Consultez [`NOTICE`](NOTICE) pour les mentions d'attribution.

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

<!-- TRANSLATIONS:START (managed by bin/translate) -->
**Languages:** [EN](README.md) · [IT](README.it.md) · [日本語](README.ja.md) · **FR** · [中文](README.zh.md)
<!-- TRANSLATIONS:END -->

# pygemc

Utilisez `pygemc` pour décrire une expérience en Python, prévisualiser sa géométrie et explorer les résultats
d'une simulation [GEMC](https://github.com/gemc/src). Par exemple, vous pouvez déplacer un détecteur, vérifier
sa nouvelle position en 3D et comparer l'énergie qui y est déposée avant et après le déplacement.

Si vous débutez avec GEMC, [essayez un notebook](https://gemc.github.io/home/#try-gemc-in-your-browser) ou
[construisez votre premier détecteur](https://gemc.github.io/home/documentation/quickstart/).

Vous pouvez préparer la géométrie et tracer des données CSV ou ROOT avec `pygemc` seul. Pour exécuter la
simulation en local, [installez également l'exécutable GEMC](https://gemc.github.io/home/installation/).

Le paquet s'installe avec pip ou lors de la compilation de GEMC à partir des sources. Il est également
préinstallé dans les images Docker de GEMC disponibles sur [Docker Hub](https://hub.docker.com/r/gemc/gemc)
(et `ghcr.io/gemc/src`).

## Installation

Pour effectuer une simulation, suivez les [instructions d'installation depuis PyPI](#stable-pypi-install-latest)
ci-dessous. Si vous développez `pygemc`, installez-le en mode éditable depuis la racine du dépôt dans un
environnement virtuel.

```shell
python -m pip install -e ".[dev]"
```

Consultez la section [Tests](#tests) pour vérifier votre environnement de développement.

### Installation de la version stable depuis PyPI (`latest`)

Utilisez une version de Python comprise entre 3.10 et 3.15 dans un environnement virtuel pour les installations
directes avec `pip`. La prise en charge de Python 3.15 est prévue pour la prochaine version. `pymeshlab` est
disponible via le groupe de dépendances facultatives `mesh`.
Sous macOS avec Homebrew, installez et sélectionnez explicitement Python 3.14 :

```shell
brew install python@3.14
/opt/homebrew/bin/python3.14 -m venv ~/venv/pygemc
source ~/venv/pygemc/bin/activate
python -m pip install --upgrade pip
```

Installez [`pygemc` depuis PyPI](https://pypi.org/project/pygemc/) avec la commande suivante :

```shell
python -m pip install pygemc
```
Dépendances facultatives pour l'analyse de fichiers ROOT :

```shell
python -m pip install "pygemc[root]"
```


À venir dans la prochaine version : installez les outils de réparation de maillages et de prévisualisation
fiable des opérations booléennes avec la commande suivante :

```shell
python -m pip install "pygemc[mesh]"
```

Ce groupe de dépendances nécessite une distribution de `pymeshlab` compatible avec votre version de Python et
votre plateforme. Si aucune n'est disponible pour Python 3.15, utilisez un environnement compatible distinct,
par exemple avec Python 3.14, pour travailler sur les maillages. Sans ces dépendances, `gemc-cure-mesh` et
`gemc-remove-holes` signalent la dépendance manquante. La prévisualisation des opérations booléennes émet un
avertissement et utilise la solution de repli VTK, moins fiable. Les fonctions de base de géométrie et
d'analyse restent disponibles.

### Installation avec GEMC

À venir dans la prochaine version : pygemc gère les environnements Python de GEMC et des systèmes CLAS12.
Son sous-projet Meson sélectionne une version de Python comprise entre 3.10 et 3.15, crée l'environnement de
compilation et enregistre le script d'installation qui installe pygemc et ses dépendances dans
`<prefix>/python_env`. GEMC et les systèmes CLAS12 utilisent tous deux l'interpréteur de compilation exporté
par le sous-projet.

Une fois `<prefix>/bin` et `<prefix>/python_env/bin` ajoutés à `PATH`, GEMC et les outils Python sont
disponibles :

```shell
gemc -v
gemc-system-template --help
gemc-sqlite --help
gemc-analyzer --help
```

<br/>

## Démarrage rapide

Créez une cible et placez un détecteur derrière celle-ci. Exécutez ces commandes dans le répertoire où vous
souhaitez conserver l'exemple.

```shell
gemc-system-template -s counter
cd counter
./counter.py
```

Le système généré contient les fichiers suivants :

| Fichier        | Rôle                                                 |
| -------------- | ---------------------------------------------------- |
| `counter.py`   | Script principal de construction de la géométrie     |
| `geometry.py`  | Exemples de volumes, dont un détecteur de flux       |
| `materials.py` | Exemple de matériau constitué de méthane gazeux      |
| `counter.yaml` | Carte de pilotage de GEMC                             |
| `README.md`    | Notes provisoires pour le détecteur généré           |

Exécutez le script avec la visualisation PyVista :

```shell
./counter.py -pv
```

Exportez une scène VTK.js :

```shell
./counter.py -pvvtk counter -pvz 0.25
```

Utilisez un arrière-plan clair et uni pour les exportations destinées à la documentation :

```shell
./counter.py -pvvtk counter -pvbg "0.92 0.92 0.98" -pvbgt none
```

Exécutez la simulation générée avec GEMC lorsque l'exécutable `gemc` compilé est disponible :

```shell
gemc counter.yaml
```

Analysez les données de sortie :

```shell
gemc-analyzer counter_t0_digitized.csv totEdep --bins 50
```

Les grandeurs que vous pouvez tracer correspondent aux colonnes numériques du fichier chargé. Elles ne sont
donc connues qu'après la lecture des données et n'apparaissent pas dans `--help`. Exécutez l'analyseur en
indiquant uniquement le nom du fichier pour afficher un résumé comprenant le nombre de lignes et d'événements
lorsque ces informations sont disponibles, ainsi que la liste `plottable <stream>: ...` pour chaque flux.
L'option explicite `--list` affiche le même résumé :

```shell
gemc-analyzer counter_t0_digitized.csv
gemc-analyzer counter_t0_digitized.csv --list
```

À venir dans la prochaine version : les fichiers CSV contenant les données de vérité de la simulation,
notamment `pid`, `opid` et les composantes des impulsions courante et initiale, permettent de tracer
`delta_p`, `delta_theta` et `delta_phi`. Seules les lignes où `pid` est égal à `opid` sont prises en compte
dans ces tracés. Les valeurs de `delta_phi` sont ramenées dans l'intervalle [-pi, pi]. Sélectionnez une seule
espèce de particules avec `--pid`, par exemple `gemc-analyzer hits_true_info.csv delta_p --pid 11`.

<br/>

# API de géométrie

En général, les scripts de géométrie créent une configuration et y publient des volumes et des matériaux :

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

## Fonctionnalités

- Classes Python pour les bases de données de géométrie et de matériaux de GEMC
- Méthodes utilitaires de `GVolume` pour les solides Geant4 courants tels que les boîtes, les tubes, les cônes
  et les trapézoïdes
- `GVolume.g4placement_type` pour choisir le constructeur actif ou passif de `G4Transform3D`
- Méthodes utilitaires de `GMaterial` pour les formules chimiques, les mélanges définis par fractions massiques
  et les propriétés optiques et de scintillation
- Gestion par `GConfiguration` des paramètres de run, de variation, de fabrique, de SQLite, d'ASCII et de PyVista
- Configuration simplifiée des scripts de détecteurs avec `autogeometry()`
- Génération de bases de données aux formats SQLite et ASCII
- Rendu PyVista, affichage interactif avec Qt et exportation au format VTK.js `.vtksz` pour l'inspection de la
  géométrie et la documentation
- Interface en ligne de commande `gemc-system-template` pour générer des systèmes de détection prêts à l'emploi
- Extraits de code Python pour les constructeurs de solides Geant4 pris en charge
- Interface en ligne de commande `gemc-sqlite` pour créer et examiner les fichiers de bases de données SQLite
  de GEMC
- Interface en ligne de commande `gemc-cure-mesh` pour simplifier et réparer les maillages CAO (STL/PLY/OBJ)
  destinés aux solides tessellés de Geant4
- Interface en ligne de commande `gemc-analyzer` pour résumer et tracer les données de sortie CSV ou ROOT de GEMC
- Fonctions de conversion d'unités pour les chaînes de caractères représentant des longueurs, des angles, des
  durées et des énergies
- Suite de tests pytest ne nécessitant pas de binaire `gemc` compilé

<br/>

## Convention de placement

`GVolume.g4placement_type` sélectionne la convention de placement Geant4 que GEMC doit utiliser pour un volume :

| Valeur    | Signification                                                                                 |
| --------- | --------------------------------------------------------------------------------------------- |
| `active`  | Convention par défaut, utilise `G4Transform3D(rotation, translation)`                          |
| `passive` | Utilise `G4PVPlacement(rotation, translation, ...)` selon les conventions de GEMC2/clas12Tags |

La plupart des nouvelles géométries GEMC3 peuvent utiliser la convention `active` par défaut. Pour les systèmes
de détection portés depuis GEMC2 qui reposent sur des rotations du repère, utilisez le réglage suivant :

```python
gvolume.g4placement_type = "passive"
```

Ce champ est enregistré dans les bases de données de géométrie SQLite. Lorsqu'un script de géométrie publie
de nouvelles lignes, la colonne manquante est ajoutée aux bases de données SQLite existantes.

Les placements CAO peuvent être publiés avec la même configuration (à venir dans la prochaine version) :

```python
from pygemc import build_cad

build_cad(cfg, "cad/cad_default.gxml", cad_dir="stls", passive=True)
build_cad(cfg, "stls/cad__default.yaml", passive=True)
```

La fonction utilitaire accepte des tables de correspondance de placement en GXML, YAML, JSON ou Python et
utilise le système, la variation, le run et le format de sortie courants de la configuration. Elle préserve les
banques de données existantes. Les chemins d'accès et les facteurs d'échelle des maillages, les placements
`copyOf`, les matériaux, les revêtements optiques et les champs de lecture sont traités de la même manière
qu'avec `gemc-sqlite -cad`. Utilisez `passive=True` pour les rotations du repère de GEMC2. `defaults` fournit
les champs communs aux volumes et `material_aliases` associe les noms des matériaux sources aux noms utilisés
à l'exécution. Les calculs de placement propres à chaque détecteur restent dans les scripts des détecteurs,
qui peuvent transmettre les résultats sous forme de liste de tables de correspondance.

Options de ligne de commande courantes acceptées par les scripts de géométrie :

| Option                       | Rôle                                                                            |
|------------------------------|---------------------------------------------------------------------------------|
| `-f`, `--factory`            | Sélectionner le format de sortie `sqlite` ou `ascii`                             |
| `-v`, `--variation`          | Sélectionner la variante de la géométrie                                         |
| `-r`, `--run`                | Sélectionner le numéro de run                                                    |
| `-sql`, `--dbhost`           | Définir le chemin d'accès au fichier SQLite                                      |
| `-pv`                        | Afficher une fenêtre PyVista                                                     |
| `-pvb`                       | Ouvrir une fenêtre de visualisation PyVistaQt en arrière-plan                    |
| `-pvvtk`                     | Exporter une scène VTK.js `.vtksz`                                               |
| `-pvz`                       | Définir le niveau de zoom pour l'exportation VTK.js                              |
| `--pyvista-variation NAME`   | Afficher une seule variante dans PyVista, par défaut la première rendue           |
| `--pyvista-fast`             | Réduire le nombre d'acteurs en regroupant les volumes PyVista pour accélérer le rendu des grandes géométries |
| `--no-pyvista-fast`          | Désactiver le regroupement automatique des volumes dans PyVista                  |
| `--pyvista-fast-threshold N` | Activer automatiquement le regroupement PyVista au-delà de `N` volumes rendus    |
| `-pvbg`                      | Définir la couleur de fond de PyVista par un nom, une valeur hexadécimale ou un triplet `r g b` |
| `-pvbgt`                     | Définir la couleur facultative en haut du dégradé de fond de PyVista ou utiliser `none` pour un fond uni |
| `--read-yaml`                | Lire la direction `g4camera` et les paramètres `g4view.background` dans un fichier YAML de GEMC |

## Visualisation avec PyVista

PyVista occupe une place centrale dans `pygemc` : les scripts de géométrie peuvent afficher le détecteur au
fur et à mesure de sa construction, ouvrir une visionneuse Qt interactive ou exporter une scène `.vtksz`
publiable dans la documentation.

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

Cliquez sur les liens pour ouvrir les scènes PyVista interactives générées à partir des exemples de GEMC.

Les pages README de GitHub ne permettent pas d'intégrer directement des fichiers `.vtksz`. Chaque image de
prévisualisation renvoie donc à la visionneuse VTK.js hébergée en ligne.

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
      <td>Générer le squelette d'un détecteur nommé <code>counter</code>.</td>
    </tr>
    <tr>
      <td><code>gemc-system-template -sl</code></td>
      <td>Lister les extraits de code disponibles pour les solides Geant4 pris en charge.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-system-template -gv G4Box</code></td>
      <td>Afficher un extrait de code pour construire un volume <code>G4Box</code>.</td>
    </tr>
    <tr>
      <td><code>gemc-system-template -gv G4Tubs -write_to geometry.py -geo_sub build_tube</code></td>
      <td>Écrire un extrait de code pour <code>G4Tubs</code> dans <code>geometry.py</code>.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-sqlite -n mydetector.sqlite</code></td>
      <td>Créer une base de données SQLite avec le schéma de géométrie et de matériaux de GEMC.</td>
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
      <td>Filtrer la liste des volumes par expérience, variante, système et numéro de run.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-cure-mesh organ.stl -o organ.stl -f 15000</code></td>
      <td>Simplifier et réparer un maillage CAO pour Geant4 (réduction à environ 15 000 facettes, fusion des
          sommets, fermeture des trous et réorientation des facettes).</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-analyzer counter_t0_digitized.csv</code></td>
      <td>Résumer un fichier de sortie CSV de GEMC et lister les grandeurs à tracer pour chaque flux.</td>
    </tr>
    <tr>
      <td><code>gemc-analyzer counter_t0_digitized.csv totEdep --bins 50</code></td>
      <td>Tracer l'histogramme d'une variable numérisée avec 50 classes.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td>
        <code>
          gemc-analyzer counter_t0_true_info.csv --plot yvsx --xlim -20 20 --ylim -20 20
        </code>
      </td>
      <td>Tracer les positions véritables des impacts simulés en représentant y en fonction de x.</td>
    </tr>
    <tr>
      <td><code>gemc-analyzer out.root E --detector flux --save energy.png</code></td>
      <td>Enregistrer une figure produite par l'analyseur à partir de données ROOT sans ouvrir d'interface
          graphique.</td>
    </tr>
  </tbody>
</table>

## Tests

[![Tests][tests-badge]][tests]
[![Python][python-badge]][pyproject]
[![PyPI][pypi-badge]][pypi]
[![Licence : Apache-2.0][license-badge]][license]
[![Documentation de GEMC][docs-badge]][docs]
[![Téléchargements Docker][dockerhub-badge]][dockerhub]

Installez le paquet en mode éditable (mode d'installation `dev`) avec ses dépendances de développement
(`pytest`, `pytest-cov`, `ruff`). L'installation en mode éditable permet également à `pytest` d'importer les
sources du répertoire `src/pygemc` du dépôt plutôt qu'un paquet wheel précédemment installé depuis PyPI,
qui masquerait ces sources et empêcherait la collecte des tests :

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

Les tests couvrent les fonctions de tracé de l'analyseur, le comportement de l'interface en ligne de commande,
la configuration de PyVista à partir de fichiers YAML et la génération de bases de données de géométrie.
Ils sont conçus pour fonctionner sans Geant4 ni exécutable `gemc` compilé. Les tests de simulation complète
font partie du système de compilation Meson du dépôt parent GEMC.

## Organisation du projet

| Chemin                 | Rôle                                                                          |
| ---------------------- | ----------------------------------------------------------------------------- |
| `src/pygemc/api/`      | Géométrie, matériaux, unités, sortie SQLite, prise en charge de PyVista et modèles |
| `src/pygemc/analyzer/` | Lecteurs CSV/ROOT, tracés et interface en ligne de commande de l'analyseur     |
| `tests/`               | Suite de tests pytest autonome                                                 |
| `.github/workflows/`   | Flux de travail pour l'intégration continue, les versions, la publication sur PyPI et l'intégration à GEMC |
| `releases/`            | Notes de version                                                              |
| `pyproject.toml`       | Métadonnées de distribution du paquet Python et scripts de console             |
| `meson.build`          | Intégration en tant que sous-projet Meson utilisée par GEMC                    |

## Documentation

- [Guide du flux de travail d'intégration continue](.github/workflows/README.md)
- [Page d'accueil de GEMC](https://gemc.github.io/home/)
- [Vue d'ensemble de l'API Python](https://gemc.github.io/home/documentation/api/pyvista_api.html)
- [Démarrage rapide](https://gemc.github.io/home/documentation/quickstart/)
- [Exemples](https://gemc.github.io/home/examples/)
- [Dépôt des sources de GEMC](https://github.com/gemc/src)
- [Dépôt des systèmes GEMC pour CLAS12](https://github.com/gemc/clas12-systems)
- [Dépôt du site web de documentation](https://github.com/gemc/home)
- [Dépôt GEMC2 / CLAS12](https://github.com/gemc/clas12Tags)

## Contribuer

Limitez chaque correctif à un objectif précis et exécutez les tests pytest pertinents avant d'ouvrir une
pull request. Si une modification affecte la compilation intégrée de GEMC, exécutez également les tests Meson
du dépôt parent pour les exemples ou modules concernés.

## Licence

`pygemc` est distribué sous la [licence Apache, version 2.0](LICENSE), la même licence que celle du dépôt
principal des sources de GEMC. Consultez [`NOTICE`](NOTICE) pour les mentions d'attribution.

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

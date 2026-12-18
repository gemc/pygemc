<!-- TRANSLATIONS:START (managed by bin/translate) -->
**Languages:** [EN](README.md) · **IT** · [日本語](README.ja.md) · [FR](README.fr.md) · [中文](README.zh.md)
<!-- TRANSLATIONS:END -->

# pygemc

Usa `pygemc` per descrivere un esperimento in Python, visualizzarne in anteprima la geometria ed esplorare i
risultati di una simulazione [GEMC](https://github.com/gemc/src). Ad esempio, puoi spostare un rivelatore,
verificarne la nuova posizione in 3D e confrontare l'energia depositata al suo interno prima e dopo lo
spostamento.

Se sei alle prime armi con GEMC, [prova un notebook](https://gemc.github.io/home/#try-gemc-in-your-browser) o
[costruisci il tuo primo rivelatore](https://gemc.github.io/home/documentation/quickstart/).

Puoi preparare la geometria e creare grafici a partire da dati CSV o ROOT con il solo `pygemc`. Per eseguire
la simulazione in locale, [installa anche l'eseguibile GEMC](https://gemc.github.io/home/installation/).

Il pacchetto si installa con pip oppure durante la compilazione di GEMC dai sorgenti. È inoltre preinstallato
nelle immagini Docker di GEMC disponibili su [Docker Hub](https://hub.docker.com/r/gemc/gemc) (e su
`ghcr.io/gemc/src`).

## Installazione

Per eseguire una simulazione, segui le [istruzioni per PyPI](#stable-pypi-install-latest) riportate di seguito.
Se sviluppi `pygemc`, esegui un'installazione in modalità modificabile dalla radice del repository in un
ambiente virtuale.

```shell
python -m pip install -e ".[dev]"
```

Consulta la sezione [Test](#tests) per verificare il tuo ambiente di sviluppo.

### Installazione della versione stabile da PyPI (`latest`)

Usa Python 3.10-3.15 in un ambiente virtuale per le installazioni dirette con `pip`. Il supporto per Python 3.15
sarà disponibile nella prossima versione. `pymeshlab` è disponibile tramite il componente opzionale `mesh`.
Su macOS con Homebrew, installa e seleziona esplicitamente Python 3.14:

```shell
brew install python@3.14
/opt/homebrew/bin/python3.14 -m venv ~/venv/pygemc
source ~/venv/pygemc/bin/activate
python -m pip install --upgrade pip
```

Installa [`pygemc` da PyPI](https://pypi.org/project/pygemc/) con:

```shell
python -m pip install pygemc
```
Dipendenze opzionali per l'analisi dei file ROOT:

```shell
python -m pip install "pygemc[root]"
```


A partire dalla prossima versione, potrai installare gli strumenti per la riparazione delle mesh e la
generazione di anteprime affidabili delle operazioni booleane con:

```shell
python -m pip install "pygemc[mesh]"
```

Questo componente opzionale richiede una distribuzione di `pymeshlab` compatibile con la versione di Python
e la piattaforma in uso. Se non ne è disponibile una per Python 3.15, usa un ambiente compatibile separato,
ad esempio con Python 3.14, per lavorare sulle mesh. Senza questo componente, `gemc-cure-mesh` e
`gemc-remove-holes` segnalano la dipendenza mancante. Per le anteprime delle operazioni booleane viene emesso
un avviso e si ricorre alla soluzione alternativa basata su VTK, meno affidabile. Le funzionalità di base per
la geometria e l'analisi restano disponibili.

### Installazione con GEMC

A partire dalla prossima versione, pygemc gestirà gli ambienti Python per GEMC e per i sistemi CLAS12.
Il sottoprogetto Meson di pygemc seleziona Python 3.10-3.15, crea l'ambiente di compilazione e registra
l'hook di installazione che installa pygemc e le sue dipendenze in `<prefix>/python_env`.
Entrambi i progetti usano l'interprete esportato dal sottoprogetto per la compilazione.

Dopo aver aggiunto `<prefix>/bin` e `<prefix>/python_env/bin` a `PATH`, puoi usare GEMC e gli strumenti Python:

```shell
gemc -v
gemc-system-template --help
gemc-sqlite --help
gemc-analyzer --help
```

<br/>

## Avvio rapido

Crea un bersaglio e un rivelatore a valle del bersaglio. Esegui questi comandi nella directory in cui vuoi
conservare l'esempio.

```shell
gemc-system-template -s counter
cd counter
./counter.py
```

Il sistema generato contiene:

| File           | Scopo                                                |
| -------------- | ---------------------------------------------------- |
| `counter.py`   | Script principale per la costruzione della geometria |
| `geometry.py`  | Volumi di esempio, incluso un rivelatore di flusso   |
| `materials.py` | Materiale di esempio costituito da metano gassoso     |
| `counter.yaml` | File di configurazione della simulazione GEMC        |
| `README.md`    | Note segnaposto per il rivelatore generato           |

Esegui lo script con la visualizzazione PyVista:

```shell
./counter.py -pv
```

Esporta una scena VTK.js:

```shell
./counter.py -pvvtk counter -pvz 0.25
```

Usa uno sfondo chiaro e uniforme per le esportazioni destinate alla documentazione:

```shell
./counter.py -pvvtk counter -pvbg "0.92 0.92 0.98" -pvbgt none
```

Quando è disponibile l'eseguibile `gemc` compilato, esegui la simulazione generata con GEMC:

```shell
gemc counter.yaml
```

Analizza l'output:

```shell
gemc-analyzer counter_t0_digitized.csv totEdep --bins 50
```

Le grandezze rappresentabili graficamente corrispondono alle colonne numeriche del file caricato, quindi sono
note solo dopo la lettura dei dati e non compaiono in `--help`. Esegui l'analizzatore specificando soltanto
il nome del file per stampare un riepilogo che include, se disponibili, il numero di righe e di eventi,
oltre all'elenco `plottable <stream>: ...` per ogni flusso di dati. Specificando esplicitamente l'opzione
`--list` si ottiene lo stesso riepilogo:

```shell
gemc-analyzer counter_t0_digitized.csv
gemc-analyzer counter_t0_digitized.csv --list
```

A partire dalla prossima versione, i file CSV con i dati di verità della simulazione che contengono `pid`,
`opid` e le componenti della quantità di moto attuale e iniziale renderanno disponibili `delta_p`,
`delta_theta` e `delta_phi`. I grafici includono solo le righe in cui `pid` coincide con `opid`. I valori di
`delta_phi` vengono ricondotti all'intervallo [-pi, pi]. Seleziona una singola specie di particelle con
`--pid`, ad esempio `gemc-analyzer hits_true_info.csv delta_p --pid 11`.

<br/>

# API per la geometria

In genere, gli script di geometria creano una configurazione e vi pubblicano volumi e materiali:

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

## Funzionalità

- Classi Python per i database di geometria e materiali di GEMC
- Metodi ausiliari di `GVolume` per i solidi Geant4 più comuni, come parallelepipedi, tubi, coni e trapezoidi
- `GVolume.g4placement_type` per selezionare il costruttore attivo o passivo di `G4Transform3D`
- Metodi ausiliari di `GMaterial` per formule chimiche, miscele definite tramite frazioni massiche e proprietà
  ottiche e di scintillazione
- Gestione delle impostazioni di run, variante, factory, SQLite, ASCII e PyVista tramite `GConfiguration`
- Funzione `autogeometry()` per semplificare la configurazione degli script dei rivelatori
- Scrittura dei database in formato SQLite e ASCII
- Rendering con PyVista, visualizzazione interattiva con Qt ed esportazione in formato VTK.js `.vtksz` per
  l'ispezione della geometria e la documentazione
- CLI `gemc-system-template` per generare sistemi di rivelatori pronti all'uso
- Frammenti di codice Python per i costruttori dei solidi Geant4 supportati
- CLI `gemc-sqlite` per creare e ispezionare i file di database SQLite di GEMC
- CLI `gemc-cure-mesh` per semplificare e riparare mesh CAD (STL/PLY/OBJ) per i solidi tassellati di Geant4
- CLI `gemc-analyzer` per riepilogare e rappresentare graficamente l'output CSV o ROOT di GEMC
- Funzioni di conversione delle unità per stringhe che esprimono lunghezze, angoli, tempi ed energie
- Suite di test pytest che non richiede un eseguibile `gemc` compilato

<br/>

## Convenzione di posizionamento

`GVolume.g4placement_type` determina quale convenzione di posizionamento di Geant4 GEMC deve usare per un volume:

| Valore    | Significato                                                                                   |
| --------- | --------------------------------------------------------------------------------------------- |
| `active`  | Convenzione predefinita, usa `G4Transform3D(rotation, translation)`                             |
| `passive` | Usa `G4PVPlacement(rotation, translation, ...)`, secondo le convenzioni di GEMC2/clas12Tags |

La maggior parte delle nuove geometrie GEMC3 può usare la convenzione predefinita `active`. Per i sistemi di
rivelatori migrati da GEMC2 che si basano sulle rotazioni dei sistemi di riferimento, è consigliabile impostare:

```python
gvolume.g4placement_type = "passive"
```

Questo campo viene scritto nei database SQLite della geometria. La colonna mancante viene aggiunta ai database
SQLite esistenti quando uno script di geometria pubblica nuove righe.

Sarà possibile pubblicare i posizionamenti CAD tramite la stessa configurazione (funzionalità in arrivo nella
prossima versione):

```python
from pygemc import build_cad

build_cad(cfg, "cad/cad_default.gxml", cad_dir="stls", passive=True)
build_cad(cfg, "stls/cad__default.yaml", passive=True)
```

La funzione accetta mappature dei posizionamenti in GXML, YAML, JSON o Python e usa il sistema, la variante,
il run e il formato di output correnti della configurazione. Conserva i banchi di dati esistenti. Gestisce i
percorsi e i fattori di scala delle mesh, i posizionamenti `copyOf`, i materiali, le superfici ottiche di
rivestimento e i campi di lettura dei segnali allo stesso modo di `gemc-sqlite -cad`. Usa `passive=True` per
le rotazioni dei sistemi di riferimento di GEMC2. `defaults` fornisce i campi comuni ai volumi e
`material_aliases` associa i nomi originali dei materiali a quelli usati in fase di esecuzione. I calcoli di
posizionamento specifici di ciascun rivelatore restano nei relativi script, che possono passarne i risultati
sotto forma di elenco di mappature.

Opzioni comuni della riga di comando accettate dagli script di geometria:

| Opzione                      | Scopo                                                                          |
|------------------------------|--------------------------------------------------------------------------------|
| `-f`, `--factory`            | Seleziona il formato di output `sqlite` o `ascii`                              |
| `-v`, `--variation`          | Seleziona la variante della geometria                                           |
| `-r`, `--run`                | Seleziona il numero di run                                                     |
| `-sql`, `--dbhost`           | Seleziona il percorso del file SQLite                                          |
| `-pv`                        | Mostra una finestra PyVista                                                    |
| `-pvb`                       | Mostra un visualizzatore PyVistaQt in esecuzione in background                 |
| `-pvvtk`                     | Esporta una scena VTK.js `.vtksz`                                              |
| `-pvz`                       | Imposta lo zoom per l'esportazione in VTK.js                                   |
| `--pyvista-variation NAME`   | Visualizza in PyVista una sola variante, per impostazione predefinita la prima renderizzata |
| `--pyvista-fast`             | Raggruppa i volumi PyVista in meno attori per accelerare il rendering di geometrie estese |
| `--no-pyvista-fast`          | Disabilita il raggruppamento automatico dei volumi in PyVista                  |
| `--pyvista-fast-threshold N` | Attiva automaticamente il raggruppamento in PyVista oltre `N` volumi renderizzati |
| `-pvbg`                      | Imposta il colore di sfondo di PyVista tramite un nome, una stringa esadecimale o una terna `r g b` |
| `-pvbgt`                     | Imposta il colore superiore opzionale della sfumatura di PyVista. Usa `none` per uno sfondo uniforme |
| `--read-yaml`                | Legge la direzione di `g4camera` e le impostazioni di `g4view.background` da un file YAML di GEMC |

## Visualizzazione con PyVista

Il supporto per PyVista è fondamentale in `pygemc`. Gli script di geometria possono mostrare il rivelatore
durante la costruzione, aprire un visualizzatore Qt interattivo o esportare una scena `.vtksz` da pubblicare
nella documentazione.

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
        Materiali
      </a>
    </td>
    <td>
      <a href="https://gemc.github.io/home/assets/vtkjs-viewer.html?fileURL=/home/assets/images/examples/scintillator_barrel/scintillator_barrel.vtksz"
         target="_blank" rel="noopener noreferrer">
        <img src="https://gemc.github.io/home/assets/images/examples/scintillator_barrel/gemc_view.png"
             alt="Scintillator Barrel PyVista" width="180"><br>
        Rivelatore cilindrico a scintillatori
      </a>
    </td>
  </tr>
</table>

Apri i collegamenti alle scene interattive PyVista generate a partire dagli esempi GEMC.

Le pagine README di GitHub non possono incorporare direttamente i file `.vtksz`, quindi l'immagine di anteprima
rimanda al visualizzatore VTK.js disponibile online.

## Strumenti da riga di comando

<table>
  <thead>
    <tr>
      <th>Comando</th>
      <th>Funzione</th>
    </tr>
  </thead>
  <tbody>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-system-template -s counter</code></td>
      <td>Genera la struttura di base di un rivelatore chiamato <code>counter</code>.</td>
    </tr>
    <tr>
      <td><code>gemc-system-template -sl</code></td>
      <td>Elenca i frammenti di codice disponibili per i solidi Geant4 supportati.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-system-template -gv G4Box</code></td>
      <td>Stampa un frammento di codice per costruire un volume di tipo <code>G4Box</code>.</td>
    </tr>
    <tr>
      <td><code>gemc-system-template -gv G4Tubs -write_to geometry.py -geo_sub build_tube</code></td>
      <td>Scrive un frammento di codice per <code>G4Tubs</code> in <code>geometry.py</code>.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-sqlite -n mydetector.sqlite</code></td>
      <td>Crea un nuovo database SQLite con lo schema di GEMC per la geometria e i materiali.</td>
    </tr>
    <tr>
      <td><code>gemc-sqlite -sql mydetector.sqlite -sv</code></td>
      <td>Apre un database esistente e ne elenca i volumi.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-sqlite -sql mydetector.sqlite -sm</code></td>
      <td>Apre un database esistente e ne elenca i materiali.</td>
    </tr>
    <tr>
      <td>
        <code>gemc-sqlite -sql mydetector.sqlite -sv -ef examples -vf default -sf counter -rf 1</code>
      </td>
      <td>Filtra i volumi elencati per esperimento, variante, sistema e numero di run.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-cure-mesh organ.stl -o organ.stl -f 15000</code></td>
      <td>Semplifica e ripara una mesh CAD per Geant4 (riduce il numero di facce a circa 15.000, unisce i vertici coincidenti, chiude i fori e riorienta le facce).</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-analyzer counter_t0_digitized.csv</code></td>
      <td>Riepiloga un file CSV di output di GEMC ed elenca le grandezze rappresentabili graficamente per ogni flusso di dati.</td>
    </tr>
    <tr>
      <td><code>gemc-analyzer counter_t0_digitized.csv totEdep --bins 50</code></td>
      <td>Crea un istogramma di una variabile digitalizzata con 50 bin.</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td>
        <code>
          gemc-analyzer counter_t0_true_info.csv --plot yvsx --xlim -20 20 --ylim -20 20
        </code>
      </td>
      <td>Rappresenta le posizioni vere degli hit simulati riportando y in funzione di x.</td>
    </tr>
    <tr>
      <td><code>gemc-analyzer out.root E --detector flux --save energy.png</code></td>
      <td>Salva un grafico generato dall'analizzatore a partire da dati ROOT senza aprire un'interfaccia grafica.</td>
    </tr>
  </tbody>
</table>

## Test

[![Test][tests-badge]][tests]
[![Python][python-badge]][pyproject]
[![PyPI][pypi-badge]][pypi]
[![Licenza: Apache-2.0][license-badge]][license]
[![Documentazione GEMC][docs-badge]][docs]
[![Download delle immagini Docker][dockerhub-badge]][dockerhub]

Installa il pacchetto in modalità modificabile (modalità di installazione `dev`) con le relative dipendenze
di sviluppo (`pytest`, `pytest-cov`, `ruff`). L'installazione in modalità modificabile fa inoltre sì che
`pytest` importi i sorgenti presenti in `src/pygemc` nel repository anziché un pacchetto wheel installato
in precedenza da PyPI, che altrimenti avrebbe la precedenza sui sorgenti e impedirebbe la raccolta dei test:

```shell
python -m pip install -e ".[dev]"
```

Esegui quindi i test Python autonomi:

```shell
pytest
pytest tests/test_analyzer.py
pytest tests/test_cli.py
pytest tests/test_gconfiguration_yaml.py
pytest tests/test_geometry.py
pytest -v
pytest -k "sqlite"
```

I test verificano la generazione dei grafici da parte dell'analizzatore, il comportamento della CLI, la
configurazione di PyVista tramite YAML e la generazione dei database della geometria. Sono progettati per
essere eseguiti senza Geant4 né un eseguibile `gemc` compilato. I test di simulazione completi fanno parte
della build Meson del progetto principale GEMC.

## Struttura del progetto

| Percorso               | Scopo                                                                         |
| ---------------------- | ----------------------------------------------------------------------------- |
| `src/pygemc/api/`      | Geometria, materiali, unità, output SQLite, supporto per PyVista e modelli      |
| `src/pygemc/analyzer/` | Lettori CSV/ROOT, generazione di grafici e CLI dell'analizzatore               |
| `tests/`               | Suite autonoma di test pytest                                                  |
| `.github/workflows/`   | Workflow di CI, rilascio, pubblicazione su PyPI e integrazione con GEMC        |
| `releases/`            | Note di rilascio                                                               |
| `pyproject.toml`       | Metadati per la distribuzione del pacchetto Python e script da riga di comando |
| `meson.build`          | Integrazione del sottoprogetto Meson usata da GEMC                             |

## Documentazione

- [Guida ai workflow di CI](.github/workflows/README.md)
- [Pagina principale di GEMC](https://gemc.github.io/home/)
- [Panoramica delle API Python](https://gemc.github.io/home/documentation/api/pyvista_api.html)
- [Avvio rapido](https://gemc.github.io/home/documentation/quickstart/)
- [Esempi](https://gemc.github.io/home/examples/)
- [Repository dei sorgenti di GEMC](https://github.com/gemc/src)
- [Repository dei sistemi GEMC per CLAS12](https://github.com/gemc/clas12-systems)
- [Repository del sito della documentazione](https://github.com/gemc/home)
- [Repository GEMC2 / CLAS12](https://github.com/gemc/clas12Tags)

## Come contribuire

Mantieni le patch mirate ed esegui i test pytest pertinenti prima di aprire una pull request. Se una modifica
influisce sulla build integrata di GEMC, esegui anche i test Meson del repository principale per gli esempi
o i moduli interessati.

## Licenza

`pygemc` è distribuito ai sensi della [licenza Apache, versione 2.0](LICENSE), la stessa licenza utilizzata
dal repository principale dei sorgenti di GEMC. Consulta [`NOTICE`](NOTICE) per le informazioni sulle attribuzioni.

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

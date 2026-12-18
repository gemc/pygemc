<!-- TRANSLATIONS:START (managed by bin/translate) -->
**Languages:** [EN](README.md) · [IT](README.it.md) · **日本語** · [FR](README.fr.md) · [中文](README.zh.md)
<!-- TRANSLATIONS:END -->

# pygemc

`pygemc` を使うと、Python で実験を記述し、ジオメトリをプレビューし、
[GEMC](https://github.com/gemc/src) シミュレーションの結果を調べることができます。たとえば、検出器を移動させ、
新しい位置を 3D で確認し、移動前後で検出器に付与されたエネルギーを比較できます。

GEMC を初めて使う場合は、[ノートブックを試す](https://gemc.github.io/home/#try-gemc-in-your-browser)か、
[最初の検出器を作成](https://gemc.github.io/home/documentation/quickstart/)してみてください。

ジオメトリの準備や CSV または ROOT データのプロットは `pygemc` だけで行えます。シミュレーションをローカルで実行するには、
[GEMC の実行ファイルもインストール](https://gemc.github.io/home/installation/)してください。

このパッケージは pip でインストールするか、GEMC をソースからビルドする際に一緒にインストールできます。
[Docker Hub](https://hub.docker.com/r/gemc/gemc) および `ghcr.io/gemc/src` で配布されている GEMC の
Docker イメージにもプリインストールされています。

## インストール

シミュレーションを行う場合は、以下の [PyPI からのインストール手順](#stable-pypi-install-latest)に従ってください。
`pygemc` を開発する場合は、仮想環境内でリポジトリのルートから編集可能モードでインストールしてください。

```shell
python -m pip install -e ".[dev]"
```

開発環境の確認方法については、[テスト](#tests)を参照してください。

### Stable PyPI Install (`latest`)

`pip` で直接インストールする場合は、仮想環境内で Python 3.10〜3.15 を使用してください。Python 3.15 への対応は
次のリリースで予定されています。`pymeshlab` はオプションの追加依存関係 `mesh` を通じて利用できます。
macOS で Homebrew を使用する場合は、Python 3.14 を明示的にインストールして選択してください。

```shell
brew install python@3.14
/opt/homebrew/bin/python3.14 -m venv ~/venv/pygemc
source ~/venv/pygemc/bin/activate
python -m pip install --upgrade pip
```

次のコマンドで [PyPI から `pygemc` をインストール](https://pypi.org/project/pygemc/)します。

```shell
python -m pip install pygemc
```
ROOT ファイルの解析用に、オプションの依存パッケージをインストールできます。

```shell
python -m pip install "pygemc[root]"
```


次のリリースでは、以下のコマンドでメッシュ修復ツールと信頼性の高いブール演算のプレビュー機能をインストールできるようになります。

```shell
python -m pip install "pygemc[mesh]"
```

この追加機能には、お使いの Python のバージョンとプラットフォームに対応した `pymeshlab` の配布パッケージが必要です。
Python 3.15 向けのパッケージがない場合は、メッシュ処理には Python 3.14 などを使用する別の互換環境を用意してください。
この追加機能をインストールしていない場合、`gemc-cure-mesh` と `gemc-remove-holes` は依存パッケージの不足を報告します。
ブール演算のプレビューでは警告が表示され、代わりに信頼性のやや劣る VTK の処理が使用されます。
基本的なジオメトリ機能と解析機能は引き続き利用できます。

### GEMC と一緒にインストール

次のリリースでは、pygemc が GEMC および CLAS12 システムの Python 環境を管理するようになります。
pygemc の Meson サブプロジェクトが Python 3.10〜3.15 のいずれかを選択し、ビルド環境を作成して、
pygemc とその依存パッケージを `<prefix>/python_env` 配下にインストールするフックを登録します。
GEMC と CLAS12 システムは、いずれもサブプロジェクトがエクスポートするビルド用インタープリターを使用します。

`<prefix>/bin` と `<prefix>/python_env/bin` を `PATH` に追加すると、GEMC と Python ツールが利用できます。

```shell
gemc -v
gemc-system-template --help
gemc-sqlite --help
gemc-analyzer --help
```

<br/>

## クイックスタート

ターゲットを作成し、その後方に検出器を配置します。この例を保存するディレクトリで次のコマンドを
実行してください。

```shell
gemc-system-template -s counter
cd counter
./counter.py
```

生成されたシステムには、次のファイルが含まれます。

| ファイル        | 用途                                         |
| -------------- | -------------------------------------------- |
| `counter.py`   | ジオメトリを構築するメインスクリプト             |
| `geometry.py`  | フラックス検出器を含むボリュームの例           |
| `materials.py` | メタンガスの材料定義の例                      |
| `counter.yaml` | GEMC のステアリングカード                     |
| `README.md`    | 生成された検出器についてのメモのひな形         |

PyVista による可視化を有効にして実行します。

```shell
./counter.py -pv
```

VTK.js シーンをエクスポートします。

```shell
./counter.py -pvvtk counter -pvz 0.25
```

ドキュメント用にエクスポートする場合は、明るい単色の背景を使用します。

```shell
./counter.py -pvvtk counter -pvbg "0.92 0.92 0.98" -pvbgt none
```

コンパイル済みの `gemc` 実行ファイルが利用できる場合は、生成されたシミュレーションを GEMC で実行します。

```shell
gemc counter.yaml
```

出力を解析します。

```shell
gemc-analyzer counter_t0_digitized.csv totEdep --bins 50
```

プロットできる量は、読み込んだファイルの数値列に対応します。データを読み込むまでわからないため、`--help` には
表示されません。ファイル名だけを指定してアナライザーを実行すると、行数とイベント数（取得できる場合）を含む概要と、
ストリームごとの `plottable <stream>: ...` リストが出力されます。`--list` オプションを明示的に指定しても、
同じ概要が出力されます。

```shell
gemc-analyzer counter_t0_digitized.csv
gemc-analyzer counter_t0_digitized.csv --list
```

次のリリースでは、`pid`、`opid`、現在および初期の運動量成分を含むシミュレーションの真値データの CSV ファイルで、
`delta_p`、`delta_theta`、`delta_phi` をプロットできるようになります。これらのプロットの対象は、`pid` が `opid` と
一致する行のみです。`delta_phi` は区間 [-pi, pi] に収まるように折り返されます。`--pid` で粒子種を 1 つ選択できます。
たとえば、`gemc-analyzer hits_true_info.csv delta_p --pid 11` のように指定します。

<br/>

# ジオメトリ API

一般的なジオメトリスクリプトでは、設定オブジェクトを作成し、そこにボリュームと材料を登録します。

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

## 機能

- GEMC のジオメトリおよび材料データベース用の Python クラス
- 直方体、円筒、円錐、台形体など、一般的な Geant4 ソリッド用の `GVolume` ヘルパー
- `G4Transform3D` の能動変換または受動変換のコンストラクターを選択する `GVolume.g4placement_type`
- 化学式、質量分率による混合物、光学特性、シンチレーション特性を定義する `GMaterial` ヘルパー
- `GConfiguration` によるラン、バリエーション、ファクトリー、SQLite、ASCII、PyVista の設定管理
- 検出器スクリプトの初期設定を簡略化する `autogeometry()`
- SQLite および ASCII 形式でのデータベース出力
- ジオメトリの確認と文書化に使える PyVista レンダリング、対話型 Qt 表示、VTK.js `.vtksz` エクスポート
- すぐに実行できる検出器システムを生成する `gemc-system-template` CLI
- サポート対象の Geant4 ソリッドのコンストラクター用 Python コードスニペット
- GEMC の SQLite データベースファイルを作成・確認する `gemc-sqlite` CLI
- Geant4 のテッセレーションソリッド用に CAD メッシュ（STL/PLY/OBJ）を簡略化・修復する `gemc-cure-mesh` CLI
- GEMC の CSV または ROOT 出力を要約・プロットする `gemc-analyzer` CLI
- 長さ、角度、時間、エネルギーを表す文字列の単位変換ヘルパー
- コンパイル済みの `gemc` バイナリを必要としない pytest テストスイート

<br/>

## 配置規約

`GVolume.g4placement_type` で、GEMC がボリュームの配置に使用する Geant4 の配置規約を選択します。

| 値         | 意味                                                                                       |
| --------- | ---------------------------------------------------------------------------------------- |
| `active`  | デフォルト。`G4Transform3D(rotation, translation)` を使用                                   |
| `passive` | `G4PVPlacement(rotation, translation, ...)` を使用。GEMC2/clas12Tags の規約に準拠           |

新規に作成する GEMC3 ジオメトリのほとんどでは、デフォルトの `active` 規約を使用できます。GEMC2 から移植した
検出器システムで座標系の回転を使用している場合は、次のように設定してください。

```python
gvolume.g4placement_type = "passive"
```

このフィールドは SQLite ジオメトリデータベースに書き込まれます。既存の SQLite データベースにこの列がない場合は、
ジオメトリスクリプトが新しい行を登録する際に列が追加され、データベースが更新されます。

同じ設定オブジェクトを使って CAD の配置情報も登録できます（次のリリースで対応予定）。

```python
from pygemc import build_cad

build_cad(cfg, "cad/cad_default.gxml", cad_dir="stls", passive=True)
build_cad(cfg, "stls/cad__default.yaml", passive=True)
```

このヘルパーは GXML、YAML、JSON または Python のマッピング形式で配置情報を受け取り、設定オブジェクトで現在指定されている
システム、バリエーション、ラン、出力形式を使用します。既存のバンクは保持されます。メッシュのパスとスケール、`copyOf` による
配置、材料、光学スキンサーフェス、読み出し用フィールドは、`gemc-sqlite -cad` と同様に処理されます。GEMC2 の座標系の
回転には `passive=True` を使用してください。`defaults` でボリューム間で共通のフィールドを指定し、`material_aliases` で
入力データの材料名を実行時の材料名に対応付けます。検出器固有の配置計算は引き続き検出器スクリプト内で行い、
その結果をマッピングのリストとして渡すことができます。

ジオメトリスクリプトで使用できる主なコマンドラインオプションを以下に示します。

| オプション                     | 用途                                                                            |
|------------------------------|--------------------------------------------------------------------------------|
| `-f`, `--factory`            | 出力形式として `sqlite` または `ascii` を選択                                     |
| `-v`, `--variation`          | ジオメトリのバリエーションを選択                                                   |
| `-r`, `--run`                | ラン番号を選択                                                                   |
| `-sql`, `--dbhost`           | SQLite ファイルのパスを指定                                                       |
| `-pv`                        | PyVista ウィンドウを表示                                                          |
| `-pvb`                       | PyVistaQt のバックグラウンドプロッターを表示                                       |
| `-pvvtk`                     | VTK.js の `.vtksz` シーンをエクスポート                                           |
| `-pvz`                       | VTK.js へのエクスポート時のズーム倍率を設定                                         |
| `--pyvista-variation NAME`   | PyVista で 1 つのバリエーションのみを描画。デフォルトは最初に描画されるバリエーション |
| `--pyvista-fast`             | PyVista のボリュームを少数のアクターにまとめ、大規模なジオメトリの描画を高速化       |
| `--no-pyvista-fast`          | PyVista の自動バッチ処理を無効化                                                  |
| `--pyvista-fast-threshold N` | 描画するボリューム数が `N` を超えたら PyVista のバッチ処理を自動的に有効化           |
| `-pvbg`                      | PyVista の背景色を色名、16 進文字列、または `r g b` の 3 つの値で指定               |
| `-pvbgt`                     | PyVista の背景グラデーションの上端の色を指定（任意）。単色の背景には `none` を使用   |
| `--read-yaml`                | GEMC の YAML から `g4camera` の方向と `g4view.background` の設定を読み込む         |

## PyVista による可視化

PyVista のサポートは `pygemc` の中心的な機能です。ジオメトリスクリプトでは、検出器を構築しながら表示したり、
対話型の Qt ビューアーを開いたり、ドキュメントで公開できる `.vtksz` シーンをエクスポートしたりできます。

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
        材料
      </a>
    </td>
    <td>
      <a href="https://gemc.github.io/home/assets/vtkjs-viewer.html?fileURL=/home/assets/images/examples/scintillator_barrel/scintillator_barrel.vtksz"
         target="_blank" rel="noopener noreferrer">
        <img src="https://gemc.github.io/home/assets/images/examples/scintillator_barrel/gemc_view.png"
             alt="Scintillator Barrel PyVista" width="180"><br>
        シンチレーターバレル
      </a>
    </td>
  </tr>
</table>

上のリンクから、GEMC の例をもとに生成された対話型の PyVista シーンを開いてみてください。

GitHub の README ページには `.vtksz` ファイルを直接埋め込めないため、プレビュー画像からウェブ上の VTK.js ビューアーに
リンクしています。

## コマンドラインツール

<table>
  <thead>
    <tr>
      <th>コマンド</th>
      <th>機能</th>
    </tr>
  </thead>
  <tbody>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-system-template -s counter</code></td>
      <td><code>counter</code> という名前の検出器のひな形を生成する。</td>
    </tr>
    <tr>
      <td><code>gemc-system-template -sl</code></td>
      <td>サポート対象の Geant4 ソリッド用コードスニペットを一覧表示する。</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-system-template -gv G4Box</code></td>
      <td><code>G4Box</code> を使ってボリュームを構築するコードスニペットを出力する。</td>
    </tr>
    <tr>
      <td><code>gemc-system-template -gv G4Tubs -write_to geometry.py -geo_sub build_tube</code></td>
      <td><code>G4Tubs</code> のコードスニペットを <code>geometry.py</code> に書き込む。</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-sqlite -n mydetector.sqlite</code></td>
      <td>GEMC のジオメトリと材料のスキーマを持つ新しい SQLite データベースを作成する。</td>
    </tr>
    <tr>
      <td><code>gemc-sqlite -sql mydetector.sqlite -sv</code></td>
      <td>既存のデータベースを開き、ボリュームを一覧表示する。</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-sqlite -sql mydetector.sqlite -sm</code></td>
      <td>既存のデータベースを開き、材料を一覧表示する。</td>
    </tr>
    <tr>
      <td>
        <code>gemc-sqlite -sql mydetector.sqlite -sv -ef examples -vf default -sf counter -rf 1</code>
      </td>
      <td>一覧表示するボリュームを実験、バリエーション、システム、ラン番号で絞り込む。</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-cure-mesh organ.stl -o organ.stl -f 15000</code></td>
      <td>Geant4 向けに CAD メッシュを簡略化・修復する（面数を約 15,000 に削減、頂点の結合、穴埋め、面の向きの修正）。</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-analyzer counter_t0_digitized.csv</code></td>
      <td>GEMC の CSV 出力ファイルの概要を表示し、ストリームごとにプロット可能な量を一覧表示する。</td>
    </tr>
    <tr>
      <td><code>gemc-analyzer counter_t0_digitized.csv totEdep --bins 50</code></td>
      <td>デジタイズされた変数を 50 ビンでプロットする。</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td>
        <code>
          gemc-analyzer counter_t0_true_info.csv --plot yvsx --xlim -20 20 --ylim -20 20
        </code>
      </td>
      <td>真のヒット位置を横軸に x、縦軸に y をとってプロットする。</td>
    </tr>
    <tr>
      <td><code>gemc-analyzer out.root E --detector flux --save energy.png</code></td>
      <td>GUI を開かずに、ROOT データからアナライザーで作成したグラフを保存する。</td>
    </tr>
  </tbody>
</table>

## Tests

[![テスト][tests-badge]][tests]
[![Python][python-badge]][pyproject]
[![PyPI][pypi-badge]][pypi]
[![ライセンス: Apache-2.0][license-badge]][license]
[![GEMC ドキュメント][docs-badge]][docs]
[![Docker プル数][dockerhub-badge]][dockerhub]

パッケージを開発用の依存パッケージ（`pytest`、`pytest-cov`、`ruff`）とともに編集可能モード（`dev` インストールモード）で
インストールします。編集可能モードでは、`pytest` がリポジトリ内の `src/pygemc` のソースをインポートするようになります。
このモードを使用しない場合、以前に PyPI からインストールした wheel が優先され、リポジトリ内のソースが読み込まれず、
テストの収集に失敗します。

```shell
python -m pip install -e ".[dev]"
```

次に、単独で実行できる Python テストを実行します。

```shell
pytest
pytest tests/test_analyzer.py
pytest tests/test_cli.py
pytest tests/test_gconfiguration_yaml.py
pytest tests/test_geometry.py
pytest -v
pytest -k "sqlite"
```

これらのテストでは、アナライザーのプロット機能、CLI の動作、YAML による PyVista の設定、ジオメトリデータベースの生成を
検証します。Geant4 やコンパイル済みの `gemc` 実行ファイルがなくても実行できるように設計されています。
シミュレーション全体のテストは、親プロジェクトである GEMC の Meson ビルドに含まれています。

## プロジェクト構成

| パス                    | 用途                                                                       |
| ---------------------- | ------------------------------------------------------------------------- |
| `src/pygemc/api/`      | ジオメトリ、材料、単位、SQLite 出力、PyVista サポート、テンプレート            |
| `src/pygemc/analyzer/` | CSV/ROOT の読み込み、プロット、アナライザー CLI                               |
| `tests/`               | 単独で実行できる pytest テストスイート                                        |
| `.github/workflows/`   | CI、リリース、PyPI への公開、GEMC との統合のためのワークフロー                 |
| `releases/`            | リリースノート                                                             |
| `pyproject.toml`       | Python パッケージのメタデータとコンソールスクリプト                           |
| `meson.build`          | GEMC の Meson サブプロジェクトとして統合するための設定                         |

## ドキュメント

- [CI ワークフローガイド](.github/workflows/README.md)
- [GEMC ホームページ](https://gemc.github.io/home/)
- [Python API の概要](https://gemc.github.io/home/documentation/api/pyvista_api.html)
- [クイックスタート](https://gemc.github.io/home/documentation/quickstart/)
- [使用例](https://gemc.github.io/home/examples/)
- [GEMC ソースリポジトリ](https://github.com/gemc/src)
- [CLAS12 GEMC システムのリポジトリ](https://github.com/gemc/clas12-systems)
- [ドキュメントサイトのリポジトリ](https://github.com/gemc/home)
- [GEMC2 / CLAS12 リポジトリ](https://github.com/gemc/clas12Tags)

## 開発への参加

パッチは変更範囲を絞り、プルリクエストを作成する前に関連する pytest のテストを実行してください。
変更が GEMC の統合ビルドに影響する場合は、影響を受ける例やモジュールについて、親リポジトリの Meson テストも実行してください。

## ライセンス

`pygemc` には、GEMC のメインソースリポジトリと同じ [Apache License, Version 2.0](LICENSE) が適用されます。
帰属表示については [`NOTICE`](NOTICE) を参照してください。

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

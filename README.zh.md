<!-- TRANSLATIONS:START (managed by bin/translate) -->
**Languages:** [EN](README.md) · [IT](README.it.md) · [日本語](README.ja.md) · [FR](README.fr.md) · **中文**
<!-- TRANSLATIONS:END -->

# pygemc

使用 `pygemc`，你可以用 Python 描述实验、预览其几何结构，并探索
[GEMC](https://github.com/gemc/src) 模拟结果。例如，你可以移动探测器，在三维视图中检查其新位置，
并比较移动前后在该处沉积的能量。

如果你是 GEMC 新手，可以[试用一个交互式笔记本](https://gemc.github.io/home/#try-gemc-in-your-browser)，或
[构建你的第一个探测器](https://gemc.github.io/home/documentation/quickstart/)。

仅使用 `pygemc` 即可构建几何结构并绘制 CSV 或 ROOT 数据图。若要在本地运行模拟，还需要
[安装 GEMC 可执行文件](https://gemc.github.io/home/installation/)。

本软件包可通过 pip 安装，也可在从源码构建 GEMC 时一并安装。
[Docker Hub](https://hub.docker.com/r/gemc/gemc) 和 `ghcr.io/gemc/src` 上的 GEMC Docker 镜像也预装了本软件包。

## 安装

如果要运行模拟，请按照下方的 [PyPI 安装说明](#stable-pypi-install-latest)操作。如果要开发
`pygemc`，请在虚拟环境中进入仓库根目录，以可编辑模式安装。

```shell
python -m pip install -e ".[dev]"
```

请参见[测试](#tests)，检查你的开发环境。

### 从 PyPI 安装稳定版（`latest`）

直接使用 `pip` 安装时，请在虚拟环境中使用 Python 3.10–3.15。对 Python 3.15 的支持将在
下一版本中推出。可通过可选依赖组 `mesh` 安装 `pymeshlab`。
在使用 Homebrew 的 macOS 上，请显式安装并选择 Python 3.14：

```shell
brew install python@3.14
/opt/homebrew/bin/python3.14 -m venv ~/venv/pygemc
source ~/venv/pygemc/bin/activate
python -m pip install --upgrade pip
```

使用以下命令[从 PyPI 安装 `pygemc`](https://pypi.org/project/pygemc/)：

```shell
python -m pip install pygemc
```
用于分析 ROOT 文件的可选依赖项：

```shell
python -m pip install "pygemc[root]"
```


下一版本将支持使用以下命令安装网格修复工具和更可靠的布尔运算预览功能：

```shell
python -m pip install "pygemc[mesh]"
```

此可选依赖组需要与你的 Python 版本和平台兼容的 `pymeshlab` 发行包。
如果没有适用于 Python 3.15 的发行包，请另建一个兼容的环境（例如 Python 3.14）来处理网格。
如果未安装此可选依赖组，`gemc-cure-mesh` 和 `gemc-remove-holes` 会报告缺少依赖项，
布尔运算预览会发出警告并回退到可靠性较低的 VTK 方案。核心几何和分析功能仍然可用。

### 随 GEMC 一起安装

从下一版本起，pygemc 将负责管理 GEMC 和 CLAS12 系统的 Python 环境。
其 Meson 子项目会选择 Python 3.10–3.15 范围内的版本，创建构建环境，并注册安装钩子，
以便将 pygemc 及其依赖项安装到 `<prefix>/python_env` 下。
GEMC 和 CLAS12 系统均使用该子项目导出的构建环境中的 Python 解释器。

将 `<prefix>/bin` 和 `<prefix>/python_env/bin` 添加到 `PATH` 后，即可使用 GEMC 和 Python 工具：

```shell
gemc -v
gemc-system-template --help
gemc-sqlite --help
gemc-analyzer --help
```

<br/>

## 快速上手

创建一个靶，并在其后方放置一个探测器。请在要保存该示例的目录中运行以下命令。

```shell
gemc-system-template -s counter
cd counter
./counter.py
```

生成的系统包含以下文件：

| 文件           | 用途                                         |
| -------------- | -------------------------------------------- |
| `counter.py`   | 构建几何结构的主脚本                         |
| `geometry.py`  | 示例几何体，包括一个通量探测器               |
| `materials.py` | 甲烷气体材料定义示例                         |
| `counter.yaml` | GEMC 控制卡                                  |
| `README.md`    | 为生成的探测器预留的说明文档                 |

运行脚本并启用 PyVista 可视化：

```shell
./counter.py -pv
```

导出 VTK.js 场景：

```shell
./counter.py -pvvtk counter -pvz 0.25
```

为文档导出场景时使用浅色纯色背景：

```shell
./counter.py -pvvtk counter -pvbg "0.92 0.92 0.98" -pvbgt none
```

如果已有编译好的 `gemc` 可执行文件，请使用 GEMC 运行生成的模拟：

```shell
gemc counter.yaml
```

分析输出：

```shell
gemc-analyzer counter_t0_digitized.csv totEdep --bins 50
```

可绘制的量取决于所加载文件中的数值列，因此只有读取数据后才能确定，
不会显示在 `--help` 中。运行分析器时仅指定文件名即可打印摘要，
其中包括行数和事件数（如有），以及每个数据流的 `plottable <stream>: ...` 列表。
显式指定 `--list` 选项也会打印相同的摘要：

```shell
gemc-analyzer counter_t0_digitized.csv
gemc-analyzer counter_t0_digitized.csv --list
```

从下一版本起，对于包含 `pid`、`opid` 以及当前动量和初始动量各分量的模拟真值 CSV 文件，
分析器将提供 `delta_p`、`delta_theta` 和 `delta_phi` 三个可绘制的量。绘图时只使用
`pid` 与 `opid` 相同的行，`delta_phi` 按周期映射到区间 [-pi, pi]。可使用 `--pid` 选择
一种粒子，例如 `gemc-analyzer hits_true_info.csv delta_p --pid 11`。

<br/>

# 几何 API

典型的几何脚本会创建一个配置对象，并向其发布几何体和材料：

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

## 功能

- 用于 GEMC 几何和材料数据库的 Python 类
- 用于构建常见 Geant4 实体（如长方体、圆管、圆锥体和梯形体）的 `GVolume` 辅助方法
- 通过 `GVolume.g4placement_type` 选择 `G4Transform3D` 的主动或被动变换构造方式
- 用于定义化学式、按质量分数配制的混合物以及光学和闪烁特性的 `GMaterial` 辅助方法
- 使用 `GConfiguration` 管理运行、变体、工厂、SQLite、ASCII 和 PyVista 配置
- 用于简化探测器脚本初始化的 `autogeometry()` 函数
- SQLite 和 ASCII 数据库输出
- 用于检查几何结构和编写文档的 PyVista 渲染、交互式 Qt 显示和 VTK.js `.vtksz` 导出功能
- 用于生成可直接运行的探测器系统的 `gemc-system-template` 命令行工具
- 适用于所支持的 Geant4 实体构造函数的 Python 代码片段
- 用于创建和检查 GEMC SQLite 数据库文件的 `gemc-sqlite` 命令行工具
- 用于简化和修复 CAD 网格（STL/PLY/OBJ）以构建 Geant4 镶嵌实体的 `gemc-cure-mesh` 命令行工具
- 用于汇总 GEMC CSV 或 ROOT 输出并绘图的 `gemc-analyzer` 命令行工具
- 用于转换长度、角度、时间和能量字符串中单位的辅助方法
- 无需已编译的 `gemc` 二进制文件即可运行的 pytest 测试套件

<br/>

## 放置约定

`GVolume.g4placement_type` 用于指定 GEMC 放置某个几何体时采用的 Geant4 放置约定：

| 值        | 含义                                                                                     |
| --------- | ---------------------------------------------------------------------------------------- |
| `active`  | 默认值，使用 `G4Transform3D(rotation, translation)`                                       |
| `passive` | 使用 `G4PVPlacement(rotation, translation, ...)`，与 GEMC2/clas12Tags 的约定一致         |

大多数新建的 GEMC3 几何模型都可以使用默认的 `active` 约定。从 GEMC2 移植且依赖
坐标系旋转的探测器系统应使用以下设置：

```python
gvolume.g4placement_type = "passive"
```

该字段会写入 SQLite 几何数据库。当几何脚本发布新数据行时，系统会自动升级现有的
SQLite 数据库，补上缺失的列。

下一版本将支持通过同一个配置对象发布 CAD 放置信息：

```python
from pygemc import build_cad

build_cad(cfg, "cad/cad_default.gxml", cad_dir="stls", passive=True)
build_cad(cfg, "stls/cad__default.yaml", passive=True)
```

该辅助函数接受 GXML、YAML、JSON 或 Python 格式的放置映射，并使用配置中当前指定的
系统、变体、运行编号和输出格式。它会保留现有的数据组（bank）。网格路径和缩放比例、`copyOf`
放置、材料、光学包覆表面和读出字段的处理方式与 `gemc-sqlite -cad` 相同。
对于 GEMC2 的坐标系旋转，请使用 `passive=True`。`defaults` 用于提供各几何体共用的字段，
`material_aliases` 用于将源材料名称映射为运行时名称。各探测器特有的放置计算
仍在探测器脚本中完成，计算结果可作为映射列表传入该函数。

几何脚本支持的常用命令行选项：

| 选项                         | 用途                                                                           |
|------------------------------|--------------------------------------------------------------------------------|
| `-f`, `--factory`            | 选择 `sqlite` 或 `ascii` 输出                                                  |
| `-v`, `--variation`          | 选择几何变体                                                                   |
| `-r`, `--run`                | 选择运行编号                                                                   |
| `-sql`, `--dbhost`           | 选择 SQLite 文件路径                                                           |
| `-pv`                        | 显示 PyVista 窗口                                                              |
| `-pvb`                       | 显示 PyVistaQt 后台绘图器                                                      |
| `-pvvtk`                     | 导出 VTK.js `.vtksz` 场景                                                      |
| `-pvz`                       | 设置 VTK.js 导出时的缩放比例                                                   |
| `--pyvista-variation NAME`   | 在 PyVista 中仅渲染一个变体，默认选择第一个渲染的变体                          |
| `--pyvista-fast`             | 将 PyVista 几何体合并为较少的渲染对象（actor），以加快大型几何模型的渲染       |
| `--no-pyvista-fast`          | 禁用 PyVista 自动批处理                                                        |
| `--pyvista-fast-threshold N` | 当渲染的几何体数量超过 `N` 时，自动启用 PyVista 批处理                         |
| `-pvbg`                      | 使用颜色名称、十六进制字符串或 `r g b` 三元组设置 PyVista 背景色                |
| `-pvbgt`                     | 设置可选的 PyVista 渐变背景顶部颜色，使用 `none` 可设为纯色背景                |
| `--read-yaml`                | 从 GEMC YAML 文件读取 `g4camera` 方向和 `g4view.background` 设置               |

## PyVista 可视化

PyVista 支持是 `pygemc` 的核心功能。几何脚本可以在构建探测器的同时显示其几何结构，
打开交互式 Qt 查看器，或导出可在文档中发布的 `.vtksz` 场景。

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
        桶形闪烁体探测器
      </a>
    </td>
  </tr>
</table>

点击上方链接，即可打开由 GEMC 示例生成的交互式 PyVista 场景。

GitHub README 页面无法直接嵌入 `.vtksz` 文件，因此预览图链接到在线托管的 VTK.js 查看器。

## 命令行工具

<table>
  <thead>
    <tr>
      <th>命令</th>
      <th>功能</th>
    </tr>
  </thead>
  <tbody>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-system-template -s counter</code></td>
      <td>生成一个名为 <code>counter</code> 的探测器基本框架。</td>
    </tr>
    <tr>
      <td><code>gemc-system-template -sl</code></td>
      <td>列出支持的 Geant4 实体构建代码片段。</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-system-template -gv G4Box</code></td>
      <td>打印用于构建 <code>G4Box</code> 几何体的代码片段。</td>
    </tr>
    <tr>
      <td><code>gemc-system-template -gv G4Tubs -write_to geometry.py -geo_sub build_tube</code></td>
      <td>将 <code>G4Tubs</code> 代码片段写入 <code>geometry.py</code>。</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-sqlite -n mydetector.sqlite</code></td>
      <td>创建一个采用 GEMC 几何和材料数据库模式的 SQLite 数据库。</td>
    </tr>
    <tr>
      <td><code>gemc-sqlite -sql mydetector.sqlite -sv</code></td>
      <td>打开现有数据库并列出其中的几何体。</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-sqlite -sql mydetector.sqlite -sm</code></td>
      <td>打开现有数据库并列出其中的材料。</td>
    </tr>
    <tr>
      <td>
        <code>gemc-sqlite -sql mydetector.sqlite -sv -ef examples -vf default -sf counter -rf 1</code>
      </td>
      <td>按实验、变体、系统和运行编号筛选要列出的几何体。</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-cure-mesh organ.stl -o organ.stl -f 15000</code></td>
      <td>简化并修复供 Geant4 使用的 CAD 网格（将面片数减至约 1.5 万、焊接顶点、填补孔洞、调整面片朝向）。</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td><code>gemc-analyzer counter_t0_digitized.csv</code></td>
      <td>汇总 GEMC CSV 输出文件的内容，并列出各数据流中可绘制的量。</td>
    </tr>
    <tr>
      <td><code>gemc-analyzer counter_t0_digitized.csv totEdep --bins 50</code></td>
      <td>将数字化后的变量绘制成包含 50 个分箱的直方图。</td>
    </tr>
    <tr style="background-color: #f6f8fa;">
      <td>
        <code>
          gemc-analyzer counter_t0_true_info.csv --plot yvsx --xlim -20 20 --ylim -20 20
        </code>
      </td>
      <td>以 x 为横坐标、y 为纵坐标，绘制模拟中的真实击中位置。</td>
    </tr>
    <tr>
      <td><code>gemc-analyzer out.root E --detector flux --save energy.png</code></td>
      <td>在不打开图形界面的情况下，保存分析器根据 ROOT 数据生成的图表。</td>
    </tr>
  </tbody>
</table>

## 测试

[![测试][tests-badge]][tests]
[![Python][python-badge]][pyproject]
[![PyPI][pypi-badge]][pypi]
[![许可证：Apache-2.0][license-badge]][license]
[![GEMC 文档][docs-badge]][docs]
[![Docker 拉取次数][dockerhub-badge]][dockerhub]

以可编辑模式（即 `dev` 安装模式）安装本软件包及其开发依赖项（`pytest`、
`pytest-cov`、`ruff`）。可编辑安装还可确保 `pytest` 导入源码树中的 `src/pygemc` 源码。
否则，先前从 PyPI 安装的 wheel 包会遮蔽这些源码，导致测试收集失败：

```shell
python -m pip install -e ".[dev]"
```

然后运行独立的 Python 测试：

```shell
pytest
pytest tests/test_analyzer.py
pytest tests/test_cli.py
pytest tests/test_gconfiguration_yaml.py
pytest tests/test_geometry.py
pytest -v
pytest -k "sqlite"
```

这些测试涵盖分析器绘图、命令行工具的行为、由 YAML 驱动的 PyVista 配置以及几何数据库的生成。
这些测试在设计上无需 Geant4 或编译好的 `gemc` 可执行文件即可运行。完整的模拟测试包含在
上层 GEMC 项目的 Meson 构建中。

## 项目结构

| 路径                   | 用途                                                                      |
| ---------------------- | ------------------------------------------------------------------------- |
| `src/pygemc/api/`      | 几何、材料、单位、SQLite 输出、PyVista 支持和模板                          |
| `src/pygemc/analyzer/` | CSV/ROOT 读取器、绘图和分析器命令行工具                                   |
| `tests/`               | 独立的 pytest 测试套件                                                     |
| `.github/workflows/`   | CI、版本发布、PyPI 发布和 GEMC 集成工作流                                 |
| `releases/`            | 发布说明                                                                  |
| `pyproject.toml`       | Python 打包元数据和控制台脚本                                              |
| `meson.build`          | GEMC 使用的 Meson 子项目集成配置                                          |

## 文档

- [CI 工作流指南](.github/workflows/README.md)
- [GEMC 主页](https://gemc.github.io/home/)
- [Python API 概览](https://gemc.github.io/home/documentation/api/pyvista_api.html)
- [快速上手](https://gemc.github.io/home/documentation/quickstart/)
- [示例](https://gemc.github.io/home/examples/)
- [GEMC 源码仓库](https://github.com/gemc/src)
- [CLAS12 GEMC 系统仓库](https://github.com/gemc/clas12-systems)
- [文档网站仓库](https://github.com/gemc/home)
- [GEMC2 / CLAS12 仓库](https://github.com/gemc/clas12Tags)

## 贡献

请确保每个补丁专注于一项改动，并在发起拉取请求前运行相关的 pytest 测试。如果改动会影响 GEMC 的
集成构建，还请在父仓库中运行受影响示例或模块的 Meson 测试。

## 许可证

`pygemc` 采用 [Apache 许可证 2.0 版](LICENSE) 授权，与 GEMC 主源码仓库使用的许可证相同。
有关署名信息，请参见 [`NOTICE`](NOTICE)。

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

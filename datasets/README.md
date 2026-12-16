# 动力煤 ZC 和硅铁 SF 数据下载与试读

组内历史开发版 **2026.12-v2.1**　·　[主仓库](../README.md)　·　[本版发行页](https://github.com/bubblewy/satellite-futures-benchmark/releases/tag/data-2026.12-v2.1)　·　[SHA-256](SHA256SUMS.txt)　·　[气象与卫星选区指南](气象与卫星.md)

普通开发只需第一个包。[网页下载](#用网页下载) · [用 Git 下载](#用-git-下载) · [升级旧仓库](#已经有旧仓库或只克隆了主分支)。已有三个包的同学可直接跳到[试读和检查](#试读和检查)。基础脚本用 Python 3.9 及以上版本，在 Windows 可把 `python3` 换成 `py -3`。以下取数和试读命令没有训练、评分或行情请求。访问 GitHub 需要已有仓库权限。

| 内容 | 完整 ZIP / 解压后 | 文件数 | 推荐用途 |
|---|---:|---:|---|
| [组员开发包](ZC-SF-dev.zip) | 1.21 MB / 9.07 MB | 25 | 直接按交易日起点、合约、期限和季度读数据与标签 |
| [扩展资料包](https://github.com/bubblewy/satellite-futures-benchmark/tree/codex/zc-sf-extra-2026.12-v2.1) | 49.87 MB / 53.53 MB | 130 | 追溯早期研究的逐合约记录、窗口、基础资料、原像元和区域掩膜 |
| [气象与卫星源文件包](https://github.com/bubblewy/satellite-futures-benchmark/tree/codex/zc-sf-source-2026.12-v2.1) | 603.17 MB / 782.44 MB | 10,797 | 按坐标取 NetCDF、全球气温报文、宁夏七日预报、三厂卫星裁片，复算主包特征 |
| 合计 | **654.24 MB / 845.05 MB** | **10,952** | 体积以每 MB 一百万字节计，按实际字节求和后取两位小数 |

本版新增源文件包，纠正两份旧说明。硅铁 `SX` 是陕西榆林府谷附近，中心为 111°E、39°N。动力煤的山西供给代理区保留原名。与[上一版](https://github.com/bubblewy/satellite-futures-benchmark/releases/tag/data-2026.12-v2)相比，主包和扩展包只更新中文说明与校验表，已有数据、标签、读取代码和划分均不变。请不要混用两个版本的 ZIP 和校验表。

## 用网页下载

先登录有仓库权限的 GitHub 账号。在一个空目录按需下载并解压以下文件。**下载完整 ZIP 后无需运行还原脚本**。只想快速看数据，下载第一个文件即可。

- [组员开发包  ZC-SF-dev.zip](https://github.com/bubblewy/satellite-futures-benchmark/releases/download/data-2026.12-v2.1/ZC-SF-dev.zip)
- [扩展资料包  ZC-SF-extra.zip](https://github.com/bubblewy/satellite-futures-benchmark/releases/download/data-2026.12-v2.1/ZC-SF-extra.zip)
- [气象与卫星源文件包分支 ZIP](https://github.com/bubblewy/satellite-futures-benchmark/archive/refs/heads/codex/zc-sf-source-2026.12-v2.1.zip)，解压外层后在含 `parts` 的目录运行 `python3 -B 取出气象与卫星.py`。

链接也能在[本版发行页](https://github.com/bubblewy/satellite-futures-benchmark/releases/tag/data-2026.12-v2.1)找到。主包还可打开[仓库中的文件](ZC-SF-dev.zip)，点击 **Download raw file**。源文件包内部的三个裁片 ZIP 由读取程序直接打开，请保留原样。

### 使用分支 ZIP

分支提供独立的下载方式。使用完整包的同学可跳过本节。分支 ZIP 需要先解压外层，再在含 `parts` 的目录执行对应命令。

- [扩展资料分支](https://github.com/bubblewy/satellite-futures-benchmark/archive/refs/heads/codex/zc-sf-extra-2026.12-v2.1.zip)　`python3 -B 取出扩展资料.py`
- [气象与卫星分支](https://github.com/bubblewy/satellite-futures-benchmark/archive/refs/heads/codex/zc-sf-source-2026.12-v2.1.zip)　`python3 -B 取出气象与卫星.py`

也可以在分支主页选择 **Code → Download ZIP**。脚本在上一级目录生成标准 ZIP 和已解压的中文文件夹。保留 `parts` 目录和校验表，无需手工合并。

### 校验完整包

| 完整文件名 | 精确字节数 | SHA-256 前 12 位 |
|---|---:|---|
| `ZC-SF-dev.zip` | 1,207,736 | `f63a31c9d1ea` |
| `ZC-SF-extra.zip` | 49,865,328 | `0cb298e1041e` |
| `ZC-SF-source.zip` | 603,171,626 | `497cfc33e77d` |

请比对[完整的 64 位指纹](SHA256SUMS.txt)。GitHub 生成的分支外层 ZIP 含脚本和分段，指纹不同。发行页自动生成的 **Source code** 只含标签对应的主分支文件。请从专用入口另取所需大包。

如果已把完整 ZIP 放在同一个目录，也可在仓库根目录运行 `python3 -B datasets/取出数据.py --all --archives "完整ZIP所在目录"`。可先按需选择 `--extra` 或 `--source`。该方式不用访问 Git 对象。

## 用 Git 下载

### 只取主包

第一次使用，在自己的研究目录打开终端，执行下面四行。使用单分支浅克隆可以跳过两个大包。

```sh
git clone --depth 1 --single-branch --branch main https://github.com/bubblewy/satellite-futures-benchmark.git
cd satellite-futures-benchmark
python3 -B datasets/取出数据.py
python3 -B "data/组员开发包/试读数据.py"
```

### 一次取出三个包

首次需要全部数据时，在空目录执行下列命令。浅克隆当前各分支可减少旧历史的传输。完整克隆当前各分支也能直接用。建议预留至少 3 GB 本地空间。

```sh
git clone --depth 1 --no-single-branch https://github.com/bubblewy/satellite-futures-benchmark.git
cd satellite-futures-benchmark
python3 -B datasets/取出数据.py --all
python3 -B "data/组员开发包/检查数据.py"
python3 -B "data/扩展资料包/检查扩展.py"
python3 -B "data/扩展资料包/与主包对齐.py"
python3 -B "data/气象与卫星源文件包/试读源文件.py"
python3 -B "data/气象与卫星源文件包/与开发包核对.py" --all
```

`--all` 会取出三个包。`--extra` 只加扩展包，`--source` 只加源文件包。脚本在本地读取固定提交中的分段，按 SHA-256 校验并自动解压。已经取过的同版数据会再核对一次。遇到冲突时保留本机文件，用 `--output` 指定新的位置即可。

### 已经有旧仓库或只克隆了主分支

先在仓库根目录确认自己位于 `main`，并保留本机改动。需要更新时执行 `git pull --ff-only origin main`。已取得相应分支的完整克隆可跳过以下 `git fetch` 命令。只缺一个包时只执行对应分支的命令。

```sh
git fetch --depth 1 origin refs/heads/codex/zc-sf-extra-2026.12-v2.1:refs/remotes/origin/codex/zc-sf-extra-2026.12-v2.1
git fetch --depth 1 origin refs/heads/codex/zc-sf-source-2026.12-v2.1:refs/remotes/origin/codex/zc-sf-source-2026.12-v2.1
python3 -B datasets/取出数据.py --all --output data/2026.12-v2.1
python3 -B "data/2026.12-v2.1/组员开发包/试读数据.py"
```

后面提到的 `data` 请换成实际输出目录。数据分支只用来取资料，日常开发留在自己的代码分支，无需合并数据分支。

## 解压后的目录

确认在同一个父目录下出现以下文件。若解压软件又套了一层同名目录，以直接包含 Python 文件的那一层为准。

```text
研究目录/
    组员开发包/
        先读我.md
        试读数据.py
        检查数据.py
        futures_data.py
    扩展资料包/                   按需获取
        检查扩展.py
        与主包对齐.py
        试读扩展.py
    气象与卫星源文件包/           按需获取
        先读我.md
        读取示例.md
        观测日历.html
        试读源文件.py
        与开发包核对.py
        source_data.py
```

## 试读和检查

### 只使用组员开发包

研究目录指放置中文文件夹的同一父目录，仓库脚本的默认位置是 `data`。在研究目录打开终端。需要 Python 3.9 或更新版本。Windows 可用 `py -3` 替换 `python3`。下列命令只读本地文件，不需要额外依赖，也不会训练模型。

```sh
python3 -B "组员开发包/试读数据.py"
python3 -B "组员开发包/检查数据.py"
```

| 试读任务 | 历史输入 | 验证输入 |
|---|---:|---:|
| ZC · 2020 年第四季度 · 单期限 1 日 | 870 × 32 | 59 × 32 |
| SF · 2026 年第三季度 · 共同日期 5 日 | 833 × 34 | 55 × 34 |

每个样本还带 20 日历史窗口。检查程序应报告 **ZC 929 个起点、SF 908 个起点，共 236 组划分**。上面的演示选择了部分特征。全部字段见包内的 `特征字典.csv`、`全部字段中文说明.csv`。

### 自己选择输入

在 `组员开发包` 文件夹中新建脚本，或将笔记本的工作目录切换到该文件夹。下面的例子给相同的日期加上卫星输入。

```python
from futures_data import load_dataset

options = dict(name="SF", quarter="2026Q3", horizon=5, split="common")
a = load_dataset(**options, modalities=["market", "weather"])
b = load_dataset(**options, modalities=["market", "weather", "satellite"])
assert a["valid"]["keys"] == b["valid"]["keys"]
print(len(a["feature_names"]), len(b["feature_names"]))
print(len(b["train"]["X"]), len(b["train"]["y"]), len(b["valid"]["X"]))
j = b["feature_names"].index("Rcore")
print(sum(not row[j] for row in b["valid"]["missing_mask"]))
```

应依次输出 `17 27`、`833 833 55`、`53`。最后一个数表示 55 个验证起点中有 53 个能得到有效厂区光谱，另外 2 个保留缺失标记。输入列数的变化不能说明预测效果。

| `modalities` 可选组 | 动力煤列数 | 硅铁列数 | 包含什么 |
|---|---:|---:|---|
| `market`（默认） | 13 | 13 | 行情变化 |
| `prices` | 7 | 7 | 当日开高低收、结算、成交量和持仓量 |
| `weather` | 11 | 4 | 气象预报与版本差异 |
| `fundamental` | 8 | — | 煤价、库存、日耗、运费与缺失标志 |
| `satellite` | — | 10 | 厂区光谱与可用性 |
| `industry` | — | 5 | 供应与开工情况 |
| `warehouse` | — | 2 | 仓单量和变化 |
| `calendar` | — | 2 | 日历特征 |

选择全部输入组时，动力煤有 39 列，硅铁有 43 列。按需选择即可。动力煤的卫星档案仅供核对覆盖情况，主包没有对应的光谱输入。

`train` 返回历史输入、历史标签和样本键，`valid` 默认只返回输入和定位信息。`history` 是同合约历史序列。查看未经补值的数据可传 `missing="raw"`。默认只用历史区计算补值。原值为空和真实零值要分开。日期、六种目标和单位详见包内 `日期、目标和缺失值.md`。

### 加入扩展资料

回到研究目录。先运行前两条，检查数据和样本匹配。第三条读取旧窗口、温度矩阵和卫星像元，需要在当前 Python 环境中安装 NumPy。

```sh
python3 -B "扩展资料包/检查扩展.py"
python3 -B "扩展资料包/与主包对齐.py"
python3 -B "扩展资料包/试读扩展.py"
```

- 扩展包应通过 121 个数据文件的检查。ZC 三张表各匹配 59 个起点，SF 宁夏专题匹配 55 个。
- `sf_industry` 为截至 2025 年的旧表，在 2026 年第三季度匹配 0 行符合预期。取该季供应及开工数据，请在主包选择 `industry`。
- 缺少 NumPy 时，可先完成上述标准库检查，再用 `python3 -m pip install numpy` 安装到自己的 Python 环境。数组示例应读到 8,932 × 144 的温度矩阵和 105 × 105 的卫星裁片。
- 对照旧研究先查 `以前的研究数据在哪里.csv`，再按 `扩展文件清单.csv` 里的对应键找表。目录 `仅供事后核验` 内的 46 个文件不得参与预测输入。

### 读取气象与卫星源文件

在研究目录运行以下命令。只取了源文件包时可以跳过最后一行，前四个命令和 HTML 观测日历均不需要额外安装库。

```sh
python3 -B "气象与卫星源文件包/试读源文件.py"
python3 -B "气象与卫星源文件包/检查完整性.py"
python3 -B "气象与卫星源文件包/查一天.py" SF 2026-09-30 --code SX
python3 -B "气象与卫星源文件包/查一天.py" MY 2026-09-30
python3 -B "气象与卫星源文件包/与开发包核对.py" --all
```

预期为硅铁陕西府谷九格均温约 14.0833 ℃。9 月 30 日当天茂烨只有分类图，硅铁交易样本采用了 9 月 25 日的双波段观测。最后一行按主包的时间规则复算全部 1,837 个起点，核对 15,495 个数值和 172 个相同缺测。只想先抽查时去掉最后一行的 `--all`。

[气象来源、日期和站点](气象与卫星.md) · [输入的可用时间](../docs/data-use.md) · [读取问题](#常见问题)

## 常见问题

| 遇到的现象 | 怎么处理 |
|---|---|
| 页面报 404 | 先确认账号已登录且有私有仓库访问权限。无需把密码或令牌发给其他人 |
| 下载太慢或浏览器拦截 | 先按单分支浅克隆取主包。需要哪个大包再单独补取对应分支。保留浏览器保护设置 |
| 提示本地缺少分段 | 在本页的“已经有旧仓库”一节运行所需分支的 `git fetch`，或用网页下载并运行随附还原脚本。主分支的网页 ZIP 不包含 Git 对象 |
| 有旧版数据或自己的修改 | 保留旧文件，新增 `--output data/2026.12-v2.1`，随后从新目录读取 |
| 下载后校验失败 | 完整取得三个标准 ZIP 后，将本页的 `SHA256SUMS.txt` 放在同一目录。macOS 运行 `shasum -a 256 -c SHA256SUMS.txt`，Linux 运行 `sha256sum -c SHA256SUMS.txt`。Windows PowerShell 用 `Get-FileHash .\ZC-SF-*.zip -Algorithm SHA256` 逐项比对。仅有部分 ZIP 时只比对已取文件 |
| 找不到 `futures_data` 或 `source_data` | 检查当前目录和示例脚本是否同层。跨包读取时，中文文件夹应在同一父目录 |
| 只看到 13 列 | 默认只取行情变化。用 `modalities` 选择组或用 `columns` 选择字段，二者选一 |
| 历史结果有 470 日或 405 日，现版数量不同 | 对照[历史协议与现版的对应关系](../tasks/README.md)，先固定期限、季度和划分，再比较 |
| 经常没有当日卫星图 | 主包可以沿用此前满足条件的影像。请按景号核对观测日、归档时间、日龄和质量，勿把缺测补成 0 |

本资料只供获授权组员在各来源许可范围内开展研究。标签随开发包可查，未划为独立盲测。请勿把解压后的数据、个人凭据或模型输出提交到 Git，勿公开转发。

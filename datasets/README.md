# 动力煤与硅铁｜下载数据并试读

**组内历史开发版 2026.12-v2**　·　[发行版与附件](https://github.com/bubblewy/satellite-futures-benchmark/releases/tag/data-2026.12-v2)　·　[任务划分](../tasks/README.md)　·　[来源与使用边界](../docs/data-use.md)

组员使用已获仓库权限的 GitHub 账号。两包都不需要行情账户。普通开发只需主包，研究原始网格、卫星像元或旧实验输入时再取扩展资料。

## 方法一　从完整克隆的仓库离线取出数据

如果已经克隆当前主分支，直接到下一段。第一次使用 Git 时，先在自己的电脑上完成 GitHub 登录并运行下列命令。不要在命令中填写密码或令牌。

    git clone https://github.com/bubblewy/satellite-futures-benchmark.git
    cd satellite-futures-benchmark

在仓库根目录**任选一条**。Python 3.9 及以上即可，Windows 可用 `py -3` 代替 `python3`。

| 需要什么 | 命令 |
|---|---|
| 只取主包 | `python3 -B datasets/取出数据.py` |
| 主包加扩展资料 | `python3 -B datasets/取出数据.py --all` |

脚本仅从本地读取，不切换分支、不联网、不训练。普通克隆包含专用数据分支的文件。主包应有 25 个文件，扩展包应有 130 个文件。重复运行会核对已有内容。如发现不同版本，脚本会停止，可用 `--output 另一个目录` 取到新位置。

如果之前只克隆了主分支，想补齐扩展资料，在仓库根目录联网运行以下命令，然后再次使用 `--all`。

    git fetch origin refs/heads/codex/zc-sf-extra-2026.12-v2:refs/remotes/origin/codex/zc-sf-extra-2026.12-v2

完成后进入仓库的 `data` 文件夹，直接看下方“试读和检查”。不需要再用方法二下载。

## 方法二　网页下载

| 下载 | 大小 | 内容 |
|---|---:|---|
| [组员开发包 · ZC-SF-dev.zip](ZC-SF-dev.zip) · [从发行页下载](https://github.com/bubblewy/satellite-futures-benchmark/releases/download/data-2026.12-v2/ZC-SF-dev.zip) | 1.21 MB | 25 个文件。已对齐的日特征、同合约 20 日窗口、开发标签、季度划分、时点表、中文字典、读取函数和示例 |
| [下载扩展资料包](https://github.com/bubblewy/satellite-futures-benchmark/archive/refs/heads/codex/zc-sf-extra-2026.12-v2.zip) | 约 50 MB | 一个版本 ZIP。取出后有 130 个文件，含逐合约行情、24／90／396 列旧窗口、40 项基本面、气象网格、三厂区卫星裁片与掩膜、产业专题等 |
| [下载校验文件](https://github.com/bubblewy/satellite-futures-benchmark/releases/download/data-2026.12-v2/SHA256SUMS.txt) | SHA-256 | 逐个比对下载得到的完整 ZIP，也可[在线查看校验值](SHA256SUMS.txt) |

**主包已随当前主分支提供。** 克隆后进入 `datasets` 目录就能看到 ZIP 和校验表。网页下载时，打开主包文件页，点击 **Download raw file**（向下箭头）。私有发行页 **Assets** 也提供相同的 ZIP 和校验值。若其中一个下载地址被浏览器拦截，可用另一个入口，无需修改浏览器安全设置。

扩展包放在[同仓库的专用数据分支](https://github.com/bubblewy/satellite-futures-benchmark/tree/codex/zc-sf-extra-2026.12-v2)，从上表直接下载即可。发行页自动生成的 Source code 保存的是当时的代码快照。若出现 404，请先确认 GitHub 账号已登录且有仓库权限。

### 网页下载后如何解压

1. 将 `ZC-SF-dev.zip` 解压到研究目录，找到内含 `试读数据.py` 的中文文件夹。普通开发可以跳过第 2、3 条。
2. 需要扩展资料时，解压上表的扩展 ZIP。文件名由 GitHub 自动生成。进入同时含有 `parts` 和 `取出扩展资料.py` 的目录，运行一次 `python3 -B 取出扩展资料.py`。Windows 可用 `py -3 -B 取出扩展资料.py`。保留 `parts` 目录即可，无需手动拼接或安装第三方库。
3. 脚本会逐段核对，在上一级目录生成完整的 `ZC-SF-extra.zip`（49,864,517 字节）并自动解压。把两个中文文件夹放在同一层。若系统额外套了一层目录，以含以下 Python 文件的那一层为准。不要混放里面的文件。

```text
    研究目录/
        组员开发包/
            先读我.md
            futures_data.py
            试读数据.py
            检查数据.py
            ZC_动力煤/
            SF_硅铁/
        扩展资料包/            可选
            先读我.md
            extra_data.py
            检查扩展.py
            与主包对齐.py
            试读扩展.py
```

解压时请使用支持 UTF-8 文件名的工具。`SHA256SUMS.txt` 中第二个指纹对应脚本还原的 `ZC-SF-extra.zip`。GitHub 生成的外层 ZIP 另有封装，不能直接用该值校验。

## 试读和检查

### 只使用组员开发包

方法一的研究目录就是仓库内的 `data`，方法二是放置两个中文文件夹的目录。在研究目录打开终端。需要 Python 3.9 或更新版本。Windows 可用 `py -3` 替换 `python3`。下列命令只读本地文件，不需要额外依赖，也不会训练模型。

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

## 常见问题

| 遇到的现象 | 怎么处理 |
|---|---|
| 找不到 `futures_data` 或示例脚本 | 先解压，检查当前目录和文件是否同层。跨包读取时，两个包应处于同一级目录 |
| 下载中断或附件域名被拦截 | 先试方法一。已配置 GitHub 访问权限且只需扩展资料时，也可以按下方命令只取数据分支 |
| 下载后打不开或校验失败 | 检查文件名、大小、版本。不要把网页另存为 ZIP。两个压缩包均在当前目录时，macOS 可运行 `shasum -a 256 -c SHA256SUMS.txt`，Windows PowerShell 可运行 `Get-FileHash .\ZC-SF-*.zip -Algorithm SHA256` 后和校验表逐项比对 |
| 只看到 13 列 | 传入需要的 `modalities`，或用 `columns` 指定字段。两者选择其一 |
| 历史结果有 470 日或 405 日，这里数量不同 | 对照[历史协议与现版的对应关系](../tasks/README.md)，先固定期限、季度和划分，再比较 |

备用下载命令只适用于已配置 GitHub 访问权限的组员，在研究目录下运行。使用浏览器下载成功的组员无需执行。

    git clone --depth 1 --single-branch --branch codex/zc-sf-extra-2026.12-v2 https://github.com/bubblewy/satellite-futures-benchmark.git extra-download
    python3 -B extra-download/取出扩展资料.py

仅供获授权组员在来源许可范围内开展研究。开发标签保存在包内，可直接查阅。正式盲测需另行留出未见时期。下载后请保存在受控目录，勿将解压数据、个人凭据或模型输出提交到 Git。

# 动力煤和硅铁数据

我把常用特征按交易日和合约对齐了。只用现成特征，下载开发包就够了。

| [数据包 v2.1](https://github.com/bubblewy/satellite-futures-benchmark/releases/tag/data-2026.12-v2.1) | 大小 | 内容 |
|---|---:|---|
| [组员开发包](https://github.com/bubblewy/satellite-futures-benchmark/releases/download/data-2026.12-v2.1/ZC-SF-dev.zip) | 1.21 MB | 每日特征、20 日窗口、标签和季度划分 |
| [扩展资料包](https://github.com/bubblewy/satellite-futures-benchmark/releases/download/data-2026.12-v2.1/ZC-SF-extra.zip) | 49.87 MB | 逐合约行情、旧实验窗口、原始矩阵和掩膜 |
| [气象与卫星源文件包](https://github.com/bubblewy/satellite-futures-benchmark/archive/refs/heads/codex/zc-sf-source-2026.12-v2.1.zip) | 603.17 MB | GFS 网格、宁夏七日预报、三家硅铁厂的卫星裁片 |

前两个包直接解压。第三个包先解压外层 ZIP，进入含 `parts` 的目录运行 `python3 -B 取出气象与卫星.py`。几个包一起用时，把解压后的中文文件夹放在同一级。[校验表](SHA256SUMS.txt)里第三个包的校验值对应还原后的 `ZC-SF-source.zip`。

## 试读

用 Python 3.9 及以上版本，在解压出的 `组员开发包` 目录下运行。Windows 可把 `python3` 换成 `py -3`。

```sh
python3 -B 试读数据.py
python3 -B 检查数据.py
```

| 品种 | 输入交易日 | 预测起点 | 数据划分 |
|---|---|---:|---:|
| 动力煤 ZC | 2017-02-07 至 2020-12-30 | 929 | 96 组 |
| 硅铁 SF | 2023-01-03 至 2026-09-30 | 908 | 140 组 |

先固定预测当天的合约，再看这份合约 1、3、5、10 个交易日后的结算价。硅铁最后一天只有输入。数据包里有标签，读取验证集时默认不返回。

## 自己选择输入

在 `组员开发包` 里运行。下面用硅铁 2026 年第三季度的数据，比较加卫星前后是否用了同一批样本。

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

输入从 17 列变成 27 列，历史样本 833 个，验证样本 55 个。53 个验证起点有核心区光谱，另两个保留缺测标记。

比较多个期限用 `common`，只看某个期限的全部可用样本用 `native`。字段见包内的 `特征字典.csv`。另见[数据可用时间](../docs/data-use.md)和[气象与卫星选区](气象与卫星.md)。

## 查旧实验用过的数据

在 `扩展资料包` 里打开 `以前的研究数据在哪里.csv` 查原表。运行 `python3 -B 检查扩展.py` 核对文件，运行 `python3 -B 与主包对齐.py` 核对样本。用 `python3 -B 试读扩展.py` 读矩阵和像元时，需先安装 NumPy。

## 用 Git 取数据

已经克隆仓库的同学，在仓库根目录运行。默认解压到 `data/`。

```sh
python3 -B datasets/取出数据.py
python3 -B "data/组员开发包/试读数据.py"
```

第一行默认只取开发包。加 `--extra` 取扩展包，加 `--source` 取源文件包，加 `--all` 取齐三个包。已有旧数据时可指定 `--output data/2026.12-v2.1`。若手头有三个完整 ZIP，可用 `--all --archives "压缩包目录"`。

### 只克隆过主分支或还在用旧版

先更新主分支，再按需补取数据分支。取齐三个包建议预留 3 GB。

```sh
git fetch --depth 1 origin refs/heads/codex/zc-sf-extra-2026.12-v2.1:refs/remotes/origin/codex/zc-sf-extra-2026.12-v2.1
git fetch --depth 1 origin refs/heads/codex/zc-sf-source-2026.12-v2.1:refs/remotes/origin/codex/zc-sf-source-2026.12-v2.1
python3 -B datasets/取出数据.py --all --output data/2026.12-v2.1
```

## 版本

- [v2.1](https://github.com/bubblewy/satellite-futures-benchmark/releases/tag/data-2026.12-v2.1) 新增气象与卫星源文件。硅铁气温区 `SX` 更正为陕西榆林府谷附近，原有数值和划分不变。
- [v2](https://github.com/bubblewy/satellite-futures-benchmark/releases/tag/data-2026.12-v2) 只有开发包和扩展包，复查旧实验时用。

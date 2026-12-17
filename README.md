# 卫星与期货时序预测

组内研究动力煤和硅铁期货的同合约结算价预测。我们关心的是，在同一批预测日期、同一信息截止时间下，增加天气预报或厂区卫星观测，能否降低预测误差。

[下载数据与试读](datasets/README.md) · [任务与日期](tasks/README.md) · [历史实验](experiments/README.md) · [论文索引](papers/README.md) · [贡献指南](CONTRIBUTING.md)

## 第一次使用

**历史开发版 2026.12-v2.1** 覆盖动力煤 929 个和硅铁 908 个交易日起点。查看行情、标签和已经对齐的气象、产业或光谱特征，只需组员开发包。请用获准访问本仓库的账号。

| 需要的资料 | 下载 | 适合做什么 |
|---|---|---|
| 组员开发包 · 1.21 MB | [完整包](https://github.com/bubblewy/satellite-futures-benchmark/releases/download/data-2026.12-v2.1/ZC-SF-dev.zip) · [仓库备份](datasets/ZC-SF-dev.zip) | 查看交易日起点、历史输入、标签、季度划分和 20 日窗口 |
| 扩展资料包 · 49.87 MB | [完整包](https://github.com/bubblewy/satellite-futures-benchmark/releases/download/data-2026.12-v2.1/ZC-SF-extra.zip) · [分支 ZIP](https://github.com/bubblewy/satellite-futures-benchmark/archive/refs/heads/codex/zc-sf-extra-2026.12-v2.1.zip) | 追溯早期窗口、逐合约记录、原有网格、裁片与掩膜 |
| 气象与卫星源文件包 · 603.17 MB | [分支 ZIP](https://github.com/bubblewy/satellite-futures-benchmark/archive/refs/heads/codex/zc-sf-source-2026.12-v2.1.zip) | 更换区域、查气象预报、读三厂像元、核对交易日用图 |

**网页下载**　登录获授权的 GitHub 账号，选上表的完整包，解压到同一目录。在该目录运行 `python3 -B "组员开发包/试读数据.py"` 即可验证读数。分支 ZIP 需先解压外层，在含 `parts` 的目录运行随附的 `取出扩展资料.py` 或 `取出气象与卫星.py`。无需手动拼接。

[详细中文步骤和校验值](datasets/README.md) · [气象与卫星的选区示例](datasets/气象与卫星.md) · [本版发行说明](https://github.com/bubblewy/satellite-futures-benchmark/releases/tag/data-2026.12-v2.1)

**用 Git 的组员**　已完整克隆并取得两个数据分支时，在仓库根目录执行下面两行。第一条默认仅取主包，需要三包时改用 `python3 -B datasets/取出数据.py --all`。只需扩展或源文件时可用 `--extra` 或 `--source` 追加相应包。已解压旧版的同学可用 `--output data/2026.12-v2.1` 另存。

```sh
python3 -B datasets/取出数据.py
python3 -B "data/组员开发包/试读数据.py"
```

首次下载只要主包，建议按[轻量克隆步骤](datasets/README.md#只取主包)操作，避免随完整克隆取回大包。使用 Python 3.9 或更新版本即可离线取数与基础试读，不用行情账号或 GPU。试读后运行 `python3 -B "data/组员开发包/检查数据.py"` 可核对 236 组划分。

本版更正硅铁第五产区 `SX` 为陕西榆林府谷附近，原数据值与划分不变。交易日可能沿用较早的卫星观测，请按[数据可用时间与使用范围](docs/data-use.md)使用。

## 用虚构数据了解提交格式

在仓库根目录运行下面的命令。只需 Python 3.9 或更新版本，无需联网、行情账户、GPU 或额外依赖。

```sh
python3 -B tools/check.py
```

程序会在临时目录生成一份预测表，校验格式并评分，再核对文献索引和历史汇总。示例全部使用虚构数据。应看到下面两行结果。

| 预测期 | 样本数 | 平均绝对误差 | 相对沿用收盘价的改善 |
|---|---:|---:|---:|
| 1 个交易日 | 2 | 1.50 元/吨 | 0.00 元/吨 |
| 5 个交易日 | 2 | 6.00 元/吨 | 0.00 元/吨 |

如果想试自己的方法，复制 [baseline.py](examples/settlement/baseline.py) 并替换 `predict(row)`。也可以直接按[四列示例](examples/settlement/example_predictions.csv)交一份 CSV。

```sh
cd examples/settlement
python3 -B baseline.py > predictions.csv
python3 -B score.py predictions.csv --reference reference.csv
```

[字段约定与报错说明](examples/settlement/README.md)里列出了任务、样本、交易日预测期和预测价格的定义。演示评分器只配套虚构样例。历史开发标签随开发包提供，正式盲测标签应另行保管。

## 哪些内容可以直接用

| 内容 | 现在能做什么 | 尚待完成 |
|---|---|---|
| [动力煤与硅铁](tasks/README.md) | 用同一读取函数选择输入、期限和季度，核对共同样本 | 独立盲测集与实时到达记录 |
| [模拟任务](examples/settlement/README.md) | 独立生成、提交和校验示例预测 | 真实任务的统一模型接入、提交和评分 |
| [历史实验](experiments/README.md) | 查看两项任务的 88 条价格误差汇总 | 在新样本上独立评估 |
| [论文](papers/README.md) | 按研究问题找论文、数据和实现入口 | 随后续复现补充结果 |
| [采集程序](collector/README.md) | 在自己的设备和权限下核对盘后文件、天气和遥感，单独只读验证 SF 行情 | 多日连续性和盘中推送验证 |

## 加入研究

先用同一份输入与收盘价参照比较。一次只改变一项信息，例如给纯行情模型加上对同一有效时刻的预报修订。报告原始样本数、共同样本数和缺测情况。贡献一篇论文时，请写清它能帮助验证哪个假设。

- [提交一个方法或实验](CONTRIBUTING.md)
- [记录数据来源和实际收到的时间](docs/data-use.md)
- [登记一次实验](experiments/record-template.md)

数据附件限获授权组员按来源许可使用，未经许可请勿外传。仓库不共享个人凭据、实时行情订阅或封存测试标签。论文原文按各自许可使用，其他文献保留正式出版入口。

# 卫星与期货时序预测

组内研究动力煤和硅铁期货的同合约结算价预测。我们关心的是，在同一批预测日期、同一信息截止时间下，增加天气预报或厂区卫星观测，能否降低预测误差。

[下载数据与试读](datasets/README.md) · [任务与日期](tasks/README.md) · [历史实验](experiments/README.md) · [论文索引](papers/README.md) · [贡献指南](CONTRIBUTING.md)

## 第一次使用

普通开发只需 **组员开发包**。需要原始网格、卫星像元或复查旧实验时，再取扩展资料。请使用已获仓库权限的账号。

**已经完整克隆仓库**　进入根目录，用 Python 3.9 或更新版本执行以下两行。第一行默认只取主包，想一次取出两包就改成 `python3 -B datasets/取出数据.py --all`。取数和试读都在离线状态下完成，不切分支、不训练。

```sh
python3 -B datasets/取出数据.py
python3 -B "data/组员开发包/试读数据.py"
```

**只通过网页下载**　主包文件页点击 **Download raw file**（向下箭头），也可从[组内发行页](https://github.com/bubblewy/satellite-futures-benchmark/releases/tag/data-2026.12-v2)的 **Assets** 下载同一文件。详细操作见[中文指南](datasets/README.md)。

| 选择 | 适合做什么 |
|---|---|
| [组员开发包 · 1.21 MB](datasets/ZC-SF-dev.zip) | 按季度读取动力煤、硅铁的行情、天气、基本面或产业变量，以及硅铁卫星特征。内含 20 日窗口、开发标签、划分和中文示例 |
| [扩展资料包 · 约 50 MB](https://github.com/bubblewy/satellite-futures-benchmark/archive/refs/heads/codex/zc-sf-extra-2026.12-v2.zip) | 追溯逐合约记录和早期实验，研究气象网格、卫星像元与区域掩膜。解压后在含 `parts` 的目录运行一次 `python3 -B 取出扩展资料.py`。读取数组另需 NumPy |

解压主包后进入含 `试读数据.py` 的组员开发包文件夹，用 Python 3.9 或更高版本运行以下命令。只读本地文件，无需行情账户或第三方库。

```sh
python3 -B 试读数据.py
python3 -B 检查数据.py
```

预期读到动力煤 929 个起点、硅铁 908 个起点，共 236 组划分。详见[中文指南、校验值和扩展示例](datasets/README.md)。请同时查看[数据可用时间和使用范围](docs/data-use.md)。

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

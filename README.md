# 卫星与期货时序预测

组内研究动力煤和硅铁期货的同合约结算价预测。我们关心的是，在同一批预测日期、同一信息截止时间下，增加天气预报或厂区卫星观测，能否降低预测误差。

[跑通示例](#第一次使用) · [任务与数据](tasks/README.md) · [历史实验](experiments/README.md) · [论文索引](papers/README.md) · [贡献指南](CONTRIBUTING.md)

## 第一次使用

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

[字段约定与报错说明](examples/settlement/README.md)里列出了任务、样本、交易日预测期和预测价格的定义。演示答案单独放在示例目录。真实任务的答案由评测方另外保管。

## 哪些内容可以直接用

| 内容 | 现在能做什么 | 尚待完成 |
|---|---|---|
| [模拟任务](examples/settlement/README.md) | 独立生成、提交和校验预测结果 | 真实数据的同一读取入口与正式提交机制 |
| [动力煤与硅铁](tasks/README.md) | 了解目标、样本及时间范围 | 分发范围核对、统一划分和版本发布 |
| [历史实验](experiments/README.md) | 查看两项任务的 88 条价格误差汇总 | 在新样本上独立评估 |
| [论文](papers/README.md) | 按研究问题找论文、数据和实现入口 | 随后续复现补充结果 |
| [采集程序](collector/README.md) | 在自己的设备和权限下核对盘后文件、天气和遥感，单独只读验证 SF 行情 | 多日连续性和盘中推送验证 |

## 加入研究

先用同一份输入与收盘价参照比较。一次只改变一项信息，例如给纯行情模型加上对同一有效时刻的预报修订。报告原始样本数、共同样本数和缺测情况。贡献一篇论文时，请写清它能帮助验证哪个假设。

- [提交一个方法或实验](CONTRIBUTING.md)
- [记录数据来源和实际收到的时间](docs/data-use.md)
- [登记一次实验](experiments/record-template.md)

本仓库不分发行情账户、交易接口密钥、原始行情和封存测试标签。可共享的论文原文按各自许可使用，其他文献保留正式出版入口。

# 卫星与期货预测文献

[全部条目 CSV](index.csv) · [CCF A 与相关专轨](ccf.md) · [原文署名与许可](ATTRIBUTION.md) · [历史实验编号](../experiments/README.md)

按研究问题收录 39 篇，每篇只设一个主目录。11 篇附原版 PDF，另外 28 篇通过出版页或作者入口阅读。20 篇提供代码或复核包入口。链接表示有复查线索，尚未在本项目中重跑这些程序。

## 从问题出发

| 我想做什么 | 先读 | 可以先检查什么 |
|---|---|---|
| 想把模型接到同一个评分程序 | [TFB](05-evaluation/README.md#tfb) | 对照 TFB 的公平比较规则，先固定样本和重训频率，再试四列预测表。 |
| 想比较行情与天气预报 | [TimeXer](01-timeseries/README.md#timexer) | 用同一批起点分别输入行情、预报水平和修订量。 |
| 想使用厂区卫星信号 | [SteelProduction](03-remote-sensing/README.md#steelproduction) | 先挑选同一厂区与附近背景区域，核对代理变量能描述的生产活动。 |
| 想知道影像在哪些日期提供信息 | [LSMI](04-multimodal/README.md#lsmi) | 先画出同一日期加影像前后的损失差，再查缺测和天气条件。 |
| 想补充另一套实时价格数据 | [RealTimeGas](02-futures/README.md#realtimegas) | 先核对复核包中的数据版本、可获得时间和分发条件。 |

## 按方向查找

| 方向 | 篇数 | 附原文 | 主要问题 |
|---|---:|---:|---|
| [01 时序预测与外生变量](01-timeseries/README.md) | 4 | 2 | 哪些变量在预测时已经可见？怎样利用它们预测多个期限的价格？ |
| [02 金融、期货与能源](02-futures/README.md) | 12 | 3 | 价格基线和数据修订会怎样改变样本外结果？能源成本怎样传导？ |
| [03 气象、卫星与遥感](03-remote-sensing/README.md) | 9 | 3 | 观测、起报、交付时间怎样对齐？遥感代理能代表哪些地面活动？ |
| [04 多模态与信息增量](04-multimodal/README.md) | 4 | 1 | 天气和影像各提供哪些增量信息？缺测会怎样影响比较？ |
| [05 数据集与评测](05-evaluation/README.md) | 10 | 2 | 怎样统一数据、划分、预测提交和评分，避免重复筛选带来的高估？ |

## 如何读索引

- 文件名按“简称 -刊会缩写年份.pdf”排列，如 `TimeXer -NeurIPS2024.pdf`。简称可为作者方法名或本库的检索短名。期刊优先使用正式卷期年，作者稿和工作稿另标版本。
- 表中 classification 区分刊会与轨道。等级按 CCF 目录中的载体登记，金融、经济、能源等方向另按用途归类。专轨和 PVLDB 独立列示。
- relative_path 给出分类和标准文件名。distribution 为 pdf 时可以在仓库直接打开，为 link 时请使用 paper_url 或 reading_url。source_sha256 对应分类时核过的那一版原文。页数指该文件的实际页数。
- related_experiment 是本组可参考的任务或方法编号。application 是迁移到期货研究时建议做的检查。它们不代表作者已经验证这些期货结论。
- 原始数据与代码许可需分别核实。文献开放阅读不代表其数据、模型和复核包适合复制到组内仓库。

## 从论文里找可补充的数据

| 线索 | 先核对的问题 |
|---|---|
| [RealTimeGas 期刊档案](https://doi.org/10.15456/jae.2025266.1900967125) | 是否有可按发布日期重建的天然气价格、版本和预测起点？能否只共享处理脚本？ |
| [OilReappraisal 复核包](https://doi.org/10.3886/E218641V4) | 原油目标是否为实际价格？取值、频率和修订时点与当前任务有何差异？ |
| [LEAR 电价工具](https://github.com/jeslago/epftoolbox) | 能否在统一输入协议下构造公开的日前价格对照？应单列电价单位和时间分辨率。 |
| [SolarCube 观测基准](https://github.com/Ruohan-Li/SolarCube) | 卫星与测站数据可否用于验证时空对齐？太阳能目标与期货价格单独评价。 |

以上都是后续候选。当前仓库只登记动力煤与硅铁两张[任务卡](../tasks/README.md)。

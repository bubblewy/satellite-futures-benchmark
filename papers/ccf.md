# CCF A 类论文与相关专轨

[五类目录](README.md) · [完整书目](index.csv)

主表包含 9 篇 A 类会议主会论文和 1 篇 A 类期刊论文。按[中国计算机学会第七版目录（2026 年 3 月）](https://www.ccf.org.cn/Academic_Evaluation/By_category/2026-03-31/870181.shtml)核对[人工智能](https://www.ccf.org.cn/Academic_Evaluation/AI/)和[数据库、数据挖掘、内容检索](https://www.ccf.org.cn/Academic_Evaluation/DM_CS/)两个领域。

NeurIPS 数据集与基准专轨、PVLDB 分列。这里的分类帮助查找论文，学校对具体论文类型的认定另行核实。

## CCF A 类会议主会（9 篇）

| 标准名与阅读笔记 | 正式出处 | 本项目可借鉴 |
|---|---|---|
| [DAG -ICML2026.pdf](01-timeseries/README.md#dag) | [ICML 2026](https://proceedings.mlr.press/v306/qiu26x.html) | 分开检验随时间变化的关联和变量间的关联，排除未来协变量泄漏。 |
| [LSMI -ICML2025.pdf](04-multimodal/README.md#lsmi) | [ICML 2025](https://proceedings.mlr.press/v267/yang25aj.html) | 对每个起点计算追加输入后的误差变化，检查收益集中在哪些时段。 |
| [UnbiasedMissing -ICCV2025.pdf](04-multimodal/README.md#unbiasedmissing) | [ICCV 2025](https://openaccess.thecvf.com/content/ICCV2025/html/Dai_Unbiased_Missing-modality_Multimodal_Learning_ICCV_2025_paper.html) | 同时报告全体日期和有效影像子集，防止无云日筛选造成偏差。 |
| [TimeXer -NeurIPS2024.pdf](01-timeseries/README.md#timexer) | [NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/0113ef4642264adc2e6924a3cbbdf532-Abstract-Conference.html) | 把预报水平和修订分开输入，先和同窗口的纯行情结果配对。 |
| [CrossViViT -NeurIPS2023.pdf](03-remote-sensing/README.md#crossvivit) | [NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/070a57c5ef1e58cc90201b11d369b3c2-Abstract-Conference.html) | 对齐遥感窗口和测站序列，把地面单模态作为对照。 |
| [DoubleAdapt -KDD2023.pdf](01-timeseries/README.md#doubleadapt) | [KDD 2023](https://doi.org/10.1145/3580305.3599315) | 按时间向前滚动，用旧窗口产生的预测检查新窗口的分布漂移。 |
| [PID-BATCH -NeurIPS2023.pdf](04-multimodal/README.md#pid-batch) | [NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/575286a73f238b6516ce0467d67eadb2-Abstract-Conference.html) | 分别添加天气、影像和两者，用同日对照判断信息是否互补。 |
| [WILDS -ICML2021.pdf](05-evaluation/README.md#wilds) | [ICML 2021](https://proceedings.mlr.press/v139/koh21a.html) | 区分同分布与跨时间评价，保留每个环境的样本量。 |
| [OGB -NeurIPS2020.pdf](05-evaluation/README.md#ogb) | [NeurIPS 2020](https://proceedings.neurips.cc/paper/2020/hash/fb60d411a5c5b72b2e7d3527cfc84fd0-Abstract.html) | 借鉴数据读取、固定划分和统一评价器的接口分工。 |

## CCF A 类期刊（1 篇）

| 标准名与阅读笔记 | 正式出处 | 本项目可借鉴 |
|---|---|---|
| [SelectionBias -JMLR2010.pdf](05-evaluation/README.md#selectionbias) | [JMLR 2010](https://www.jmlr.org/papers/v11/cawley10a.html) | 为调参与最终评估预留不同时间段，避免重复使用测试集。 |

## NeurIPS 数据集与基准专轨（5 篇）

| 标准名与阅读笔记 | 正式出处 | 本项目可借鉴 |
|---|---|---|
| [Time-IMM -NeurIPS2025.pdf](04-multimodal/README.md#time-imm) | [NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/4199594d3c15736df2bf5274fa3155f4-Abstract-Datasets_and_Benchmarks_Track.html) | 保存每一模态的时间、缺失标记及上次可用观测距今时长。 |
| [SolarCube -NeurIPS2024.pdf](03-remote-sensing/README.md#solarcube) | [NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/06477eb61ea6b85c6608d42a222462df-Abstract-Datasets_and_Benchmarks_Track.html) | 把站点、格点和观测时间组成样本键，明确质量过滤。 |
| [FinRL-Meta -NeurIPS2022.pdf](05-evaluation/README.md#finrl-meta) | [NeurIPS 2022](https://proceedings.neurips.cc/paper_files/paper/2022/hash/0bf54b80686d2c4dc0808c2e98d430f7-Abstract.html) | 分开管理数据、实验环境和模型，避免混用交易收益与价格误差。 |
| [PDEBench -NeurIPS2022.pdf](05-evaluation/README.md#pdebench) | [NeurIPS 2022](https://proceedings.neurips.cc/paper_files/paper/2022/hash/0a9747136d411fb83f0cf81820d44afb-Abstract-Datasets_and_Benchmarks.html) | 将输入通道、网格元数据与评测规则分别存档。 |
| [Monash -NeurIPS2021.pdf](05-evaluation/README.md#monash) | [NeurIPS 2021](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/eddea82ad2755b24c4e168c5fc2ebd40-Abstract-round2.html) | 数据卡统一标注频率、预测长度和缺失值语义。 |

## PVLDB 论文 · VLDB 体系（1 篇）

| 标准名与阅读笔记 | 正式出处 | 本项目可借鉴 |
|---|---|---|
| [TFB -PVLDB2024.pdf](05-evaluation/README.md#tfb) | [PVLDB 2024](https://doi.org/10.14778/3665844.3665863) | 固定划分、预处理、重训频率和评价器，让不同模型共用一套样本。 |

另有 1 篇 B 类期刊论文、10 篇金融、经济或综合领域代表期刊论文和 12 篇领域专题期刊论文，详见[总表](index.csv)。

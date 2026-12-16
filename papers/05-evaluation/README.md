# 05　数据集与评测

[返回总目录](../README.md) · [按刊会检索](../ccf.md) · [实验编号](../../experiments/README.md)

怎样统一数据、划分、预测提交和评分，避免重复筛选带来的高估？

共 10 篇，其中 2 篇可在本目录打开。

| 论文 | 研究资料 | 可以借鉴的实验 |
|---|---|---|
| [TFB](#tfb) | 多任务时序预测评测 | ZC、SF 统一评测 |
| [Monash](#monash) | 跨领域时间序列集合 | 两项任务的数据卡 |
| [WILDS](#wilds) | 跨地区和时间的分布变化 | ZC、SF 跨年评价 |
| [SelectionBias](#selectionbias) | 模型选择与泛化误差估计 | 独立留出测试 |
| [PerformanceEstimation](#performanceestimation) | 时序模型的性能估计 | 按时间滚动验证 |
| [DataSnooping](#datasnooping) | 技术规则筛选与自助抽样 | 规格登记和多重比较 |
| [MCS](#mcs) | 多模型逐期损失矩阵 | 同日起点的损失矩阵 |
| [OGB](#ogb) | 图学习数据集和评测工具 | 统一提交和评分接口 |
| [PDEBench](#pdebench) | 多物理场时空预测数据 | 卫星网格与时空输入 |
| [FinRL-Meta](#finrl-meta) | 金融市场环境与基准 | 金融实验的分层组织 |

## TFB

**TFB: Towards Comprehensive and Fair Benchmarking of Time Series Forecasting Methods**

Qiu 等 · PVLDB 2024 · PVLDB 论文 · VLDB 体系 · 论文集 · 原文 15 页

固定划分、预处理、重训频率和评价器，让不同模型共用一套样本。

[出版页](https://doi.org/10.14778/3665844.3665863) · [代码](https://github.com/decisionintelligence/TFB)

[TFB -PVLDB2024.pdf](TFB%20-PVLDB2024.pdf) · [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) · [署名与版本](../ATTRIBUTION.md)

## Monash

**Monash Time Series Forecasting Archive**

Godahewa et al. · NeurIPS 2021 · NeurIPS 数据集与基准专轨 · 数据集与基准专轨版 · 原文 14 页

数据卡统一标注频率、预测长度和缺失值语义。

[出版页](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/eddea82ad2755b24c4e168c5fc2ebd40-Abstract-round2.html) · [数据档案](https://forecastingdata.org/) · [代码](https://github.com/rakshitha123/TSForecasting)

检索文件名 `Monash -NeurIPS2021.pdf`。本目录仅收录链接。

## WILDS

**WILDS: A Benchmark of in-the-Wild Distribution Shifts**

Koh et al. · ICML 2021 · CCF A 类会议主会 · PMLR 论文集版 · 原文 28 页

区分同分布与跨时间评价，保留每个环境的样本量。

[出版页](https://proceedings.mlr.press/v139/koh21a.html) · [代码](https://github.com/p-lambda/wilds)

[WILDS -ICML2021.pdf](WILDS%20-ICML2021.pdf) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [署名与版本](../ATTRIBUTION.md)

## SelectionBias

**On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation**

Cawley & Talbot · JMLR 2010 · CCF A 类期刊 · JMLR 期刊版 · 原文 29 页

为调参与最终评估预留不同时间段，避免重复使用测试集。

[出版页](https://www.jmlr.org/papers/v11/cawley10a.html) · 公开实现待核实

检索文件名 `SelectionBias -JMLR2010.pdf`。本目录仅收录链接。

## PerformanceEstimation

**Evaluating time series forecasting models: an empirical study on performance estimation methods**

Cerqueira, Torgo & Mozetič · ML 2020 · CCF B 类期刊 · Springer 期刊版 · 原文 32 页

比较滚动起点与时间留出法，禁止打乱时间形成随机切分。

[出版页](https://doi.org/10.1007/s10994-020-05910-7) · 公开实现待核实

检索文件名 `PerformanceEstimation -ML2020.pdf`。本目录仅收录链接。

## DataSnooping

**Data-Snooping, Technical Trading Rule Performance, and the Bootstrap**

Sullivan, Timmermann & White · JF 1999 · 金融、经济或综合领域代表期刊 · 期刊版 · 原文 45 页

记录实际尝试过的全部规格，在多重比较后解释最佳结果。

[出版页](https://doi.org/10.1111/0022-1082.00163) · 公开实现待核实

检索文件名 `DataSnooping -JF1999.pdf`。本目录仅收录链接。

## MCS

**The Model Confidence Set**

Hansen, Lunde & Nason · Econometrica 2011 · 金融、经济或综合领域代表期刊 · 期刊版 · 原文 45 页

保留逐日配对损失与不确定性，避免只看误差排名。

[出版页](https://doi.org/10.3982/ECTA5771) · 公开实现待核实

检索文件名 `MCS -Econometrica2011.pdf`。本目录仅收录链接。

## OGB

**Open Graph Benchmark: Datasets for Machine Learning on Graphs**

Hu et al. · NeurIPS 2020 · CCF A 类会议主会 · 会议论文集版 · 原文 16 页

借鉴数据读取、固定划分和统一评价器的接口分工。

[出版页](https://proceedings.neurips.cc/paper/2020/hash/fb60d411a5c5b72b2e7d3527cfc84fd0-Abstract.html) · [代码](https://github.com/snap-stanford/ogb)

检索文件名 `OGB -NeurIPS2020.pdf`。本目录仅收录链接。

## PDEBench

**PDEBench: An Extensive Benchmark for Scientific Machine Learning**

Takamoto et al. · NeurIPS 2022 · NeurIPS 数据集与基准专轨 · 数据集与基准专轨版 · 原文 16 页

将输入通道、网格元数据与评测规则分别存档。

[出版页](https://proceedings.neurips.cc/paper_files/paper/2022/hash/0a9747136d411fb83f0cf81820d44afb-Abstract-Datasets_and_Benchmarks.html) · [代码](https://github.com/pdebench/PDEBench)

检索文件名 `PDEBench -NeurIPS2022.pdf`。本目录仅收录链接。

## FinRL-Meta

**FinRL-Meta: Market Environments and Benchmarks for Data-Driven Financial Reinforcement Learning**

Liu et al. · NeurIPS 2022 · NeurIPS 数据集与基准专轨 · 数据集与基准专轨版 · 原文 15 页

分开管理数据、实验环境和模型，避免混用交易收益与价格误差。

[出版页](https://proceedings.neurips.cc/paper_files/paper/2022/hash/0bf54b80686d2c4dc0808c2e98d430f7-Abstract.html) · [代码](https://github.com/AI4Finance-Foundation/FinRL-Meta)

检索文件名 `FinRL-Meta -NeurIPS2022.pdf`。本目录仅收录链接。

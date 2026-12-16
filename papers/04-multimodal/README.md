# 04　多模态与信息增量

[返回总目录](../README.md) · [按刊会检索](../ccf.md) · [实验编号](../../experiments/README.md)

天气和影像各提供哪些增量信息？缺测会怎样影响比较？

共 4 篇，其中 1 篇可在本目录打开。

| 论文 | 研究资料 | 可以借鉴的实验 |
|---|---|---|
| [PID-BATCH](#pid-batch) | 多模态输入和目标变量 | SF 的 C、W、R、WR |
| [LSMI](#lsmi) | 逐样本多模态交互 | SF 日期层面的误差分解 |
| [UnbiasedMissing](#unbiasedmissing) | 模态缺失下的多模态学习 | SF 的 Q、QW、QR、QWR |
| [Time-IMM](#time-imm) | 不规则多模态多变量时间序列 | SF 缺测和观测间隔 |

## PID-BATCH

**Quantifying & Modeling Multimodal Interactions: An Information Decomposition Framework**

Liang 等 · NeurIPS 2023 · CCF A 类会议主会 · 论文集 · 原文 43 页

分别添加天气、影像和两者，用同日对照判断信息是否互补。

[出版页](https://proceedings.neurips.cc/paper_files/paper/2023/hash/575286a73f238b6516ce0467d67eadb2-Abstract-Conference.html) · [代码](https://github.com/pliang279/PID)

检索文件名 `PID-BATCH -NeurIPS2023.pdf`。本目录仅收录链接。

## LSMI

**Efficient Quantification of Multimodal Interaction at Sample Level**

Yang、Wang、Hu · ICML 2025 · CCF A 类会议主会 · PMLR 267 论文集 · 原文 16 页

对每个起点计算追加输入后的误差变化，检查收益集中在哪些时段。

[出版页](https://proceedings.mlr.press/v267/yang25aj.html) · [代码](https://github.com/GeWu-Lab/LSMI_Estimator)

[LSMI -ICML2025.pdf](LSMI%20-ICML2025.pdf) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [署名与版本](../ATTRIBUTION.md)

## UnbiasedMissing

**Unbiased Missing-modality Multimodal Learning**

Dai 等 · ICCV 2025 · CCF A 类会议主会 · CVF 会议版 · 原文 11 页

同时报告全体日期和有效影像子集，防止无云日筛选造成偏差。

[出版页](https://openaccess.thecvf.com/content/ICCV2025/html/Dai_Unbiased_Missing-modality_Multimodal_Learning_ICCV_2025_paper.html) · 公开实现待核实

检索文件名 `UnbiasedMissing -ICCV2025.pdf`。本目录仅收录链接。

## Time-IMM

**Time-IMM: A Dataset and Benchmark for Irregular Multimodal Multivariate Time Series**

Chang 等 · NeurIPS 2025 · NeurIPS 数据集与基准专轨 · 论文集 · 原文 50 页

保存每一模态的时间、缺失标记及上次可用观测距今时长。

[出版页](https://proceedings.neurips.cc/paper_files/paper/2025/hash/4199594d3c15736df2bf5274fa3155f4-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/blacksnail789521/IMM-TSF)

检索文件名 `Time-IMM -NeurIPS2025.pdf`。本目录仅收录链接。

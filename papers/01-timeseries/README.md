# 01　时序预测与外生变量

[返回总目录](../README.md) · [按刊会检索](../ccf.md) · [实验编号](../../experiments/README.md)

哪些变量在预测时已经可见？怎样利用它们预测多个期限的价格？

共 4 篇，其中 2 篇可在本目录打开。

| 论文 | 研究资料 | 可以借鉴的实验 |
|---|---|---|
| [DoubleAdapt](#doubleadapt) | 股票趋势与滚动训练窗口 | ZC、SF 滚动窗口 |
| [TimeXer](#timexer) | 目标序列及外生变量 | ZC 的 B、T_L、T_LR 和 SF 的 C、W |
| [DAG](#dag) | 多变量序列与外部协变量 | SF 的 C、W、R、WR |
| [TFT](#tft) | 静态属性、历史观测与已知未来量 | SF 的 1、3、5、10 日多期限任务 |

## DoubleAdapt

**DoubleAdapt: A Meta-learning Approach to Incremental Learning for Stock Trend Forecasting**

Zhao, Kong & Shen · KDD 2023 · CCF A 类会议主会 · 作者扩展稿 · arXiv v3 · 原文 14 页

按时间向前滚动，用旧窗口产生的预测检查新窗口的分布漂移。

[出版页](https://doi.org/10.1145/3580305.3599315) · [作者版或机构入口](https://arxiv.org/abs/2306.09862v3) · [代码](https://github.com/SJTU-DMTai/qlib)

检索文件名 `DoubleAdapt -KDD2023.pdf`。本目录仅收录链接。

## TimeXer

**TimeXer: Empowering Transformers for Time Series Forecasting with Exogenous Variables**

Wang 等 · NeurIPS 2024 · CCF A 类会议主会 · 作者版 arXiv v4 · 原文 30 页

把预报水平和修订分开输入，先和同窗口的纯行情结果配对。

[出版页](https://proceedings.neurips.cc/paper_files/paper/2024/hash/0113ef4642264adc2e6924a3cbbdf532-Abstract-Conference.html) · [作者版或机构入口](https://arxiv.org/abs/2402.19072v4) · [代码](https://github.com/thuml/TimeXer)

[TimeXer -NeurIPS2024.pdf](TimeXer%20-NeurIPS2024.pdf) · [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) · [署名与版本](../ATTRIBUTION.md)

## DAG

**DAG: A Dual Correlation Network for Time Series Forecasting with Exogenous Variables**

Qiu 等 · ICML 2026 · CCF A 类会议主会 · PMLR 306 论文集 · 原文 20 页

分开检验随时间变化的关联和变量间的关联，排除未来协变量泄漏。

[出版页](https://proceedings.mlr.press/v306/qiu26x.html) · [代码](https://github.com/decisionintelligence/DAG)

[DAG -ICML2026.pdf](DAG%20-ICML2026.pdf) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [署名与版本](../ATTRIBUTION.md)

## TFT

**Temporal Fusion Transformers for Interpretable Multi-horizon Time Series Forecasting**

Lim、Arık、Loeff、Pfister · IJF 2021 · 领域专题期刊 · 作者版 arXiv v3 · 原文 27 页

按可得时间拆分合约属性、历史行情和已发布预报，再按期限比较。

[出版页](https://doi.org/10.1016/j.ijforecast.2021.03.012) · [作者版或机构入口](https://arxiv.org/abs/1912.09363v3) · [代码](https://github.com/google-research/google-research/tree/master/tft)

检索文件名 `TFT -IJF2021.pdf`。本目录仅收录链接。

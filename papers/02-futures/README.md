# 02　金融、期货与能源

[返回总目录](../README.md) · [按刊会检索](../ccf.md) · [实验编号](../../experiments/README.md)

价格基线和数据修订会怎样改变样本外结果？能源成本怎样传导？

共 12 篇，其中 3 篇可在本目录打开。

| 论文 | 研究资料 | 可以借鉴的实验 |
|---|---|---|
| [TSMOM](#tsmom) | 跨资产期货及远期收益 | ZC 的 A、B 和 SF 的 A、C |
| [EquityPremium](#equitypremium) | 股权溢价及宏观预测量 | ZC、SF 样本外参照 |
| [CommodityFutures](#commodityfutures) | 多种商品期货和现货价格 | ZC、SF 目标定义 |
| [LEAR](#lear) | 多个市场的日前电价 | ZC、SF 价格参照 |
| [RealTimeOil](#realtimeoil) | 实时版本的原油价格及宏观变量 | ZC 天气起报版本 |
| [OilReappraisal](#oilreappraisal) | 实时原油预测的复核样本 | ZC、SF 历史结果复核 |
| [ThermalCoal](#thermalcoal) | 中国能源期货价格 | ZC 分解与切分 |
| [WeatherNews](#weathernews) | 天气消息、成交与波动 | SF 的 L、D、E |
| [EnergyPassThrough](#energypassthrough) | 美国制造业行业与能源成本 | SF 能源成本机制 |
| [RealTimeGas](#realtimegas) | 天然气实时价格与预测输入 | 候选天然气数据集 |
| [OrangeJuice](#orangejuice) | 橙汁期货与低温冲击 | 天气事件对照 |
| [SPO](#spo) | 带约束的决策问题与成本系数 | 评分目标与下游用途 |

## TSMOM

**Time series momentum**

Moskowitz, Ooi & Pedersen · JFE 2012 · 金融、经济或综合领域代表期刊 · 期刊版 · 原文 23 页

建立滞后动量参照，区分连续收益与同合约结算价两个目标。

[出版页](https://doi.org/10.1016/j.jfineco.2011.11.003) · [作者版或机构入口](https://www.aqr.com/Insights/Research/Journal-Article/Time-Series-Momentum) · 公开实现待核实

检索文件名 `TSMOM -JFE2012.pdf`。本目录仅收录链接。

## EquityPremium

**A Comprehensive Look at The Empirical Performance of Equity Premium Prediction**

Welch & Goyal · RFS 2008 · 金融、经济或综合领域代表期刊 · 期刊版 · 原文 54 页

先比较样本外朴素参照，禁止事后选择表现最好的年份。

[出版页](https://doi.org/10.1093/rfs/hhm014) · [NBER 工作稿](https://www.nber.org/papers/w10483) · 公开实现待核实

检索文件名 `EquityPremium -RFS2008.pdf`。本目录仅收录链接。

## CommodityFutures

**The Predictive Content of Commodity Futures**

Chinn & Coibion · JFM 2014 · 领域专题期刊 · 期刊版 · 原文 30 页

把期货预测现货与预测同合约结算价分成独立任务。

[出版页](https://doi.org/10.1002/fut.21615) · [作者版或机构入口](https://www.ssc.wisc.edu/~mchinn/chinn_coibion_JFM2014.pdf) · 公开实现待核实

检索文件名 `CommodityFutures -JFM2014.pdf`。本目录仅收录链接。

## LEAR

**Forecasting day-ahead electricity prices: A review of state-of-the-art algorithms, best practices and an open-access benchmark**

Lago、Marcjasz、De Schutter、Weron · ApplEnergy 2021 · 领域专题期刊 · 期刊版 · 原文 21 页

保留季节性和线性基线，比较统一预测窗口下的样本外误差。

[出版页](https://doi.org/10.1016/j.apenergy.2021.116983) · [代码](https://github.com/jeslago/epftoolbox)

[LEAR -ApplEnergy2021.pdf](LEAR%20-ApplEnergy2021.pdf) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [署名与版本](../ATTRIBUTION.md)

## RealTimeOil

**Real-Time Forecasts of the Real Price of Oil**

Baumeister、Kilian · JBES 2012 · 领域专题期刊 · 2011 年 7 月作者稿 · 原文 43 页

每个起点只选当时已经发布的版本，不把事后修订提前。

[出版页](https://doi.org/10.1080/07350015.2011.648859) · [作者版或机构入口](https://www.frbsf.org/wp-content/uploads/sites/4/Kilian_Real-Time-Forecasts-of-the-Real-Price-of-Oil.pdf) · 公开实现待核实

检索文件名 `RealTimeOil -JBES2012.pdf`。本目录仅收录链接。

## OilReappraisal

**A Reappraisal of Real-Time Forecasts of the Real Price of Oil**

Benyo、Ellwanger、Snudden · EconInquiry 2026 · 领域专题期刊 · LCERPA 2025-7 工作稿 · 原文 16 页

更换评价期和数据版本，检查早期结果能否保持。

[出版页](https://doi.org/10.1111/ecin.70009) · [作者版或机构入口](https://lcerpa.org/files/LCERPA_2025_7.pdf) · [复核包](https://doi.org/10.3886/E218641V4)

检索文件名 `OilReappraisal -EconInquiry2026.pdf`。本目录仅收录链接。

## ThermalCoal

**Forecasting China’s Short-Term Energy Futures Price Using a Novel Secondary Decomposition-Optimized System**

Jiang、Zhang、Zhang · ComputEcon 2025 · 领域专题期刊 · 期刊版 · 原文 35 页

复查时间切分和分解窗口，防止全样本预处理影响早期样本。

[出版页](https://doi.org/10.1007/s10614-024-10840-w) · 公开实现待核实

[ThermalCoal -ComputEcon2025.pdf](ThermalCoal%20-ComputEcon2025.pdf) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [署名与版本](../ATTRIBUTION.md)

## WeatherNews

**Information, Trading, and Volatility: Evidence from Weather-Sensitive Markets**

Fleming、Kirby、Ostdiek · JF 2006 · 金融、经济或综合领域代表期刊 · 期刊版 · 原文 32 页

区分新消息、可预见季节变化以及流动性差异。

[出版页](https://doi.org/10.1111/j.1540-6261.2006.01007.x) · 公开实现待核实

检索文件名 `WeatherNews -JF2006.pdf`。本目录仅收录链接。

## EnergyPassThrough

**Energy Cost Pass-Through in US Manufacturing: Estimates and Implications for Carbon Taxes**

Ganapati、Shapiro、Walker · AEJApplied 2020 · 领域专题期刊 · 期刊版 · 12(2) · 原文 40 页

把电价冲击到制造成本的传导当成待验证机制，保留传导时滞。

[出版页](https://doi.org/10.1257/app.20180474) · [作者版或机构入口](https://sganapati.com/files/Ganapati_Shapiro_Walker_Energy_Cost_Pass-Through_AEJ_AE_2020.pdf) · [复核包](https://doi.org/10.3886/E110643V1)

检索文件名 `EnergyPassThrough -AEJApplied2020.pdf`。本目录仅收录链接。

## RealTimeGas

**Forecasting Natural Gas Prices in Real Time**

Baumeister、Huber、Lee、Ravazzolo · JAE 2026 · 领域专题期刊 · 2025 年在线版 · 2026 年卷期 · 原文 17 页

用有明确数据版本的天然气实验设计另一项实时价格任务。

[出版页](https://doi.org/10.1002/jae.70018) · [作者版或机构入口](https://pure.iiasa.ac.at/id/eprint/20981/1/J%20of%20Applied%20Econometrics%20-%202025%20-%20Baumeister%20-%20Forecasting%20Natural%20Gas%20Prices%20in%20Real%20Time.pdf) · [复核包](https://doi.org/10.15456/jae.2025266.1900967125)

[RealTimeGas -JAE2026.pdf](RealTimeGas%20-JAE2026.pdf) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) · [署名与版本](../ATTRIBUTION.md)

## OrangeJuice

**Do Asset Prices Reflect Fundamentals? Freshly Squeezed Evidence from the OJ Market**

Boudoukh、Richardson、Shen、Whitelaw · JFE 2007 · 金融、经济或综合领域代表期刊 · 作者或机构公开期刊原文 · 原文 16 页

对可能影响供给的极端天气事先划分事件窗口。

[出版页](https://doi.org/10.1016/j.jfineco.2004.06.017) · [作者版或机构入口](https://pages.stern.nyu.edu/~rwhitela/papers/fcoj%20jfe07.pdf) · 公开实现待核实

检索文件名 `OrangeJuice -JFE2007.pdf`。本目录仅收录链接。

## SPO

**Smart “Predict, then Optimize”**

Elmachtoub & Grigas · ManageSci 2022 · 金融、经济或综合领域代表期刊 · 期刊版 · 原文 19 页

区分价格预测误差和决策损失，保留价格任务的独立评测。

[出版页](https://doi.org/10.1287/mnsc.2020.3922) · 公开实现待核实

检索文件名 `SPO -ManageSci2022.pdf`。本目录仅收录链接。

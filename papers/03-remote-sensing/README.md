# 03　气象、卫星与遥感

[返回总目录](../README.md) · [按刊会检索](../ccf.md) · [实验编号](../../experiments/README.md)

观测、起报、交付时间怎样对齐？遥感代理能代表哪些地面活动？

共 9 篇，其中 3 篇可在本目录打开。

| 论文 | 研究资料 | 可以借鉴的实验 |
|---|---|---|
| [CrossViViT](#crossvivit) | 地面辐照度和时空影像 | SF 的 W 与 WR |
| [SolarCube](#solarcube) | 卫星观测和地面太阳能测站 | SF 遥感数据卡 |
| [PowerOfWeather](#powerofweather) | 天气预报和电价 | ZC 的 T_L、T_LR |
| [WindUpdates](#windupdates) | 欧洲日内电力市场和风电预报修订 | ZC 的 T_OD、T_ODR 和 SF 的 D、E |
| [NightLights](#nightlights) | 夜间灯光与经济增长 | SF 的 P 与 BG |
| [SatellitePoverty](#satellitepoverty) | 卫星影像、夜光与调查标签 | SF 代理变量的外部验证 |
| [SteelProduction](#steelproduction) | 工业设施遥感与生产活动 | SF 的 P、BG、F、I |
| [EyeInTheSky](#eyeinthesky) | 私人卫星观测与原油库存公告 | SF 影像可用时点 |
| [SatelliteRetail](#satelliteretail) | 零售客流卫星代理与财务公告 | SF 披露与到达时间 |

## CrossViViT

**Improving Day-Ahead Solar Irradiance Time Series Forecasting by Leveraging Spatio-Temporal Context**

Boussif 等 · NeurIPS 2023 · CCF A 类会议主会 · 论文集 · 原文 26 页

对齐遥感窗口和测站序列，把地面单模态作为对照。

[出版页](https://proceedings.neurips.cc/paper_files/paper/2023/hash/070a57c5ef1e58cc90201b11d369b3c2-Abstract-Conference.html) · [代码](https://github.com/gitbooo/CrossViVit)

检索文件名 `CrossViViT -NeurIPS2023.pdf`。本目录仅收录链接。

## SolarCube

**SolarCube: An Integrative Benchmark Dataset Harnessing Satellite and In-situ Observations for Large-scale Solar Energy Forecasting**

Li 等 · NeurIPS 2024 · NeurIPS 数据集与基准专轨 · 论文集 · 原文 15 页

把站点、格点和观测时间组成样本键，明确质量过滤。

[出版页](https://proceedings.neurips.cc/paper_files/paper/2024/hash/06477eb61ea6b85c6608d42a222462df-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/Ruohan-Li/SolarCube)

检索文件名 `SolarCube -NeurIPS2024.pdf`。本目录仅收录链接。

## PowerOfWeather

**The power of weather**

Huurman, Ravazzolo & Zhou · CSDA 2012 · 领域专题期刊 · Norges Bank 2008/8 工作稿，含副标题 · 原文 33 页

比较预测时已经发布的天气与实际观测的差异。

[出版页](https://doi.org/10.1016/j.csda.2010.06.021) · [作者版或机构入口](https://www.econstor.eu/bitstream/10419/209899/1/nb-wp2008-08.pdf) · 公开实现待核实

检索文件名 `PowerOfWeather -CSDA2012.pdf`。本目录仅收录链接。

## WindUpdates

**How wind forecast updates are balanced in coupled European intraday markets**

Boehnke, Kolkmann, Leisen & Weber · IETRPG 2024 · 领域专题期刊 · 期刊版 · 原文 21 页

固定目标时刻，再用不同起报版本计算修订量。

[出版页](https://doi.org/10.1049/rpg2.13065) · [作者版或机构入口](https://duepublico2.uni-due.de/servlets/MCRFileNodeServlet/duepublico_derivate_00084161/IET_Renew_Power_Gen_2024_18_1997.pdf) · 公开实现待核实

[WindUpdates -IETRPG2024.pdf](WindUpdates%20-IETRPG2024.pdf) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [署名与版本](../ATTRIBUTION.md)

## NightLights

**Measuring Economic Growth from Outer Space**

Henderson, Storeygard & Weil · AER 2012 · 金融、经济或综合领域代表期刊 · 期刊版 · 原文 35 页

对照空间尺度和背景亮度，检验遥感代理的测量误差。

[出版页](https://doi.org/10.1257/aer.102.2.994) · [作者版或机构入口](https://s4.brown.edu/sites/default/files/2024-01/Henderson%20Storeygard%20Weil%20AER%20April%202012.pdf) · 公开实现待核实

检索文件名 `NightLights -AER2012.pdf`。本目录仅收录链接。

## SatellitePoverty

**Combining satellite imagery and machine learning to predict poverty**

Jean et al. · Science 2016 · 金融、经济或综合领域代表期刊 · 期刊版 · 原文 6 页

先检验代理变量能否预测地面标签，再论证跨区域迁移。

[出版页](https://doi.org/10.1126/science.aaf7894) · [作者版或机构入口](https://cs.stanford.edu/~ermon/papers/JeanEtAl2016.pdf) · 公开实现待核实

检索文件名 `SatellitePoverty -Science2016.pdf`。本目录仅收录链接。

## SteelProduction

**A geospatial approach to measuring economic activity**

Yang、Ai、Arkolakis · NatCommun 2026 · 领域专题期刊 · 期刊版 · 第 17 卷 12321 · 原文 11 页

用相同厂区和生产时间核对代理信号，设置附近背景环带。

[出版页](https://doi.org/10.1038/s41467-026-78786-1) · [代码](https://github.com/geospatial-economic-measurement/steel)

[SteelProduction -NatCommun2026.pdf](SteelProduction%20-NatCommun2026.pdf) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [署名与版本](../ATTRIBUTION.md)

## EyeInTheSky

**Eye in the sky: Private satellites and government macro data**

Mukherjee、Panayotov、Shon · JFE 2021 · 金融、经济或综合领域代表期刊 · HKUST IEMS 2019-68 工作稿 · 原文 48 页

比较卫星首次可见、正式公告和行情反应的先后关系。

[出版页](https://doi.org/10.1016/j.jfineco.2021.03.002) · [作者版或机构入口](https://iems.ust.hk/assets/publications/working-papers-2019/iemswp2019-68.pdf) · 公开实现待核实

检索文件名 `EyeInTheSky -JFE2021.pdf`。本目录仅收录链接。

## SatelliteRetail

**On the Capital Market Consequences of Big Data: Evidence from Outer Space**

Katona、Painter、Patatoukas、Zeng · JFQA 2025 · 领域专题期刊 · 2024 年在线版 · 2025 年卷期 · 原文 29 页

拆开观测日、供应商交付日和正式披露日，避免回看偏误。

[出版页](https://doi.org/10.1017/S0022109023001448) · 公开实现待核实

[SatelliteRetail -JFQA2025.pdf](SatelliteRetail%20-JFQA2025.pdf) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [署名与版本](../ATTRIBUTION.md)

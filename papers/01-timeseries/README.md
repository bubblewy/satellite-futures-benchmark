# 时序预测与外生变量

[论文目录](../README.md) · [完整书目](../index.csv) · [PDF 署名与许可](../ATTRIBUTION.md)

## DoubleAdapt

[KDD 2023](https://doi.org/10.1145/3580305.3599315) · [其他版本](https://arxiv.org/abs/2306.09862v3) · [代码](https://github.com/SJTU-DMTai/qlib)

滚动训练时，检查新旧时间窗口的数据分布差异。

## TimeXer

[NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/0113ef4642264adc2e6924a3cbbdf532-Abstract-Conference.html) · [PDF](TimeXer%20-NeurIPS2024.pdf) · [其他版本](https://arxiv.org/abs/2402.19072v4) · [代码](https://github.com/thuml/TimeXer)

分别看气温预报值和预报修订量对结算价预测的影响。

## DAG

[ICML 2026](https://proceedings.mlr.press/v306/qiu26x.html) · [PDF](DAG%20-ICML2026.pdf) · [代码](https://github.com/decisionintelligence/DAG)

检查模型是否用到了预测当时还拿不到的变量。

## TFT

[IJF 2021](https://doi.org/10.1016/j.ijforecast.2021.03.012) · [其他版本](https://arxiv.org/abs/1912.09363v3) · [代码](https://github.com/google-research/google-research/tree/master/tft)

区分合约属性、历史行情和已发布的预报，再比较不同期限的误差。

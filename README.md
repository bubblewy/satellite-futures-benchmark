# 卫星与期货时序预测

我在做动力煤（ZC）和硅铁（SF）的结算价预测，想看看加入天气预报能否降低误差。硅铁还用到了宁夏厂区的卫星影像。

用现成特征做实验，下载[组员开发包](https://github.com/bubblewy/satellite-futures-benchmark/releases/download/data-2026.12-v2.1/ZC-SF-dev.zip)（1.21 MB）就够了。解压后，在 `组员开发包` 的上一级目录运行下面这行。需要 Python 3.9 或以上版本，不用装第三方库。

```sh
python3 -B 组员开发包/试读数据.py
```

- [数据下载与读取](datasets/README.md)　选品种、季度、预测期限和输入特征。
- [气象与卫星](datasets/气象与卫星.md)　查气象格点，按厂区和日期看影像。
- [数据采集](collector/README.md)　下载公开资料，验证天勤行情。
- [相关论文](papers/README.md)　按研究方向查原文和代码。

数据仅供组内研究。使用前看一下[数据的可用时间](docs/data-use.md)。个人开发从 `main` 新建分支，账号、采集记录和预测明细留在本机。

# resamplestate

## 题面（可直接粘贴）

流式重采样要跨块保相位：第二块必须接着第一块的相位走，不能重新起头。构造参数 up 与 down 为不小于 1 的整数，否则抛 ValueError。resample(samples) 返回本次输出并推进相位；phase() 返回当前相位；ratio() 返回 up 除 down；reset() 返回是否成功。边界：up 或 down 为 0、samples 为空、样本 NaN、reset 后相位、连续两次 reset，都要给出确定行为；其中前两类与 NaN 抛 ValueError，空样本返回空列表且相位不变。硬性能：二十万样本分块重采样总耗时不超过 300 毫秒；朴素做法每次从头重算，必然超时。结构性要求：必须维护「相位 + 上一块末尾样本」两个状态，跨块拼接只补一次插值。领域约束：分块输出拼接后必须与一次性重采样逐值一致（误差不超过 1e-9），且累计输出长度等于 ceil(累计输入乘 up 除 down)。 工作目录为仓库内的 resamplestate/。 验收：cd resamplestate && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd resamplestate && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：音视频处理
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖

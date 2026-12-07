# midiloop

## 题面（可直接粘贴）

事件必须量化到网格：不量化会让同一拍的事件散在小数 tick 上。构造参数 ppq 为正整数每拍脉冲数，否则抛 ValueError。add(tick, channel, note) 返回是否成功，tick 为非负整数，channel 0 到 15，note 0 到 127；quantize(tick) 返回量化后的 tick；next(limit) 返回量化后不大于 limit 的事件（按 tick、channel、note 升序）；count() 返回条数。边界：ppq 为 0、tick 为负、channel 或 note 越界、重复 add、limit 为负，都要给出确定行为；全部抛 ValueError（重复返回 False）。硬性能：二十万次 add 与 next 交替执行总耗时不超过 300 毫秒；朴素做法每次全量排序，必然超时。结构性要求：必须维护「按 (量化 tick, channel, note) 排序的索引」，next 只取前缀。领域约束：量化必须按最近的 ppq 除以 4 网格取整（四舍五入到最近格），且同 tick 内先 channel 后 note。 工作目录为仓库内的 midiloop/。 验收：cd midiloop && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd midiloop && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：音视频处理
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖

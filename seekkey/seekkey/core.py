"""视频跳转必须落到关键帧：随便找个偏移解码器会花屏。add_key(offset, t) 返回是否成功，offset 与 t 为非负有限数且都递增。seek(t) 返回不晚于 t 的最近关键帧偏移（无则 -1）；next_key(offset) 返回严格大于该偏移的下一个关键帧偏移（无则 -1）；size() 返回关键帧数。边界：offset 或 t 为负、倒退、NaN、seek 早于首个关键帧、next_key 在末尾；其中负值、倒退、NaN 抛 ValueError，早于首个或到末尾返回 -1。硬性能：十万次 seek 与 next_key 交替执行总耗时不超过 150 毫秒；朴素做法线性扫描，必然超时。结构性要求：必须维护「关键帧时间数组 + 偏移数组」两张有序结构，两个查询都走二分。领域约束：seek 只能返回关键帧偏移（绝不返回非关键帧位置），next_key 必须严格大于给定偏移且是下一个关键帧。 工作目录为仓库内的 seekkey/。 验收：cd seekkey && python -m pytest tests -q。 实现只允许使用 Python 标准库。"""


class SeekKey:
    """视频跳转必须落到关键帧：随便找个偏移解码器会花屏。构造参数 无；add_key(offset, t) 返回是否成功，offset 与 t 为非负有限数且都递增。seek(t) 返回不晚于 t 的最近关键帧偏移（无则 -1）；next_key(offset) 返回严格大于该偏移的下一个关键帧偏移（无则 -1）；size() 返回关键帧数。边界：offset 或 t 为负、倒退、NaN、seek 早于首个关键帧、next_key 在末尾，都要给出确定行为；其中负值、倒退、NaN 抛 ValueError，早于首个或到末尾返回 -1。硬性能：二十万次 seek 与 next_key 交替执行总耗时不超过 300 毫秒；朴素做法线性扫描，必然超时。结构性要求：必须维护「关键帧时间数组 + 偏移数组」两张有序结构，两个查询都走二分。领域约束：seek 只能返回关键帧偏移（绝不返回非关键帧位置），next_key 必须严格大于给定偏移且是下一个关键帧。"""

    def __init__(self):
        """构造"""
        raise NotImplementedError

    def add_key(self, offset, t):
        """加关键帧"""
        raise NotImplementedError

    def seek(self, t):
        """跳转"""
        raise NotImplementedError

    def next_key(self, offset):
        """下一关键帧"""
        raise NotImplementedError

    def size(self):
        """数量"""
        raise NotImplementedError

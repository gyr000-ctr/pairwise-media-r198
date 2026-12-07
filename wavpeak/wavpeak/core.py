"""缩略波形流式追加：新样本到达必须逐级增量更新，不能整段重建。构造参数 levels 为不小于 1 的整数，非法抛 ValueError。append(sample) 返回是否更新；peaks(lo, hi) 返回该区间 (min, max)；level(i) 返回第 i 级数据；count() 返回样本数；rebuild() 返回重建级数。边界：sample 为 NaN、levels 为 0、区间反序、区间越界、空数据取 peaks；其中前两类抛 ValueError，区间反序返回 (0, 0)，空数据返回 (0, 0)。硬性能：十万样本逐个 append 总耗时不超过 150 毫秒；朴素做法每次重建所有级，必然超时。结构性要求：必须维护「逐级 (min, max) 数组 + 每级尾块暂存」，append 只改动受影响的尾块。领域约束：第 i+1 级每个元素必须由第 i 级相邻两项合并（min 取小、max 取大），peaks 必须与逐样本 min/max 一致。 工作目录为仓库内的 wavpeak/。 验收：cd wavpeak && python -m pytest tests -q。 实现只允许使用 Python 标准库。"""


class WavPeak:
    """缩略波形流式追加：新样本到达必须逐级增量更新，不能整段重建。构造参数 levels 为不小于 1 的整数，否则抛 ValueError。append(sample) 返回是否更新；peaks(lo, hi) 返回该区间 (min, max)；level(i) 返回第 i 级数据；count() 返回样本数；rebuild() 返回重建级数。边界：sample 为 NaN、levels 为 0、区间反序、区间越界、空数据取 peaks，都要给出确定行为；其中前两类抛 ValueError，区间反序返回 (0, 0)，空数据返回 (0, 0)。硬性能：二十万样本逐个 append 总耗时不超过 300 毫秒；朴素做法每次重建所有级，必然超时。结构性要求：必须维护「逐级 (min, max) 数组 + 每级尾块暂存」，append 只改动受影响的尾块。领域约束：第 i+1 级每个元素必须由第 i 级相邻两项合并（min 取小、max 取大），peaks 必须与逐样本 min/max 一致。"""

    def __init__(self, levels):
        """构造"""
        raise NotImplementedError

    def append(self, sample):
        """追加"""
        raise NotImplementedError

    def peaks(self, lo, hi):
        """区间峰谷"""
        raise NotImplementedError

    def level(self, i):
        """级数据"""
        raise NotImplementedError

    def count(self):
        """样本数"""
        raise NotImplementedError

    def rebuild(self):
        """重建级数"""
        raise NotImplementedError

"""缩略波形流式追加（wavpeak）。

结构（题面硬性要求）：

* ``_raw`` / ``_lv[0]``：第 0 级，原始样本标量数组，``count()`` 即其长度。
* ``_lv[i]``（``1 <= i < levels``）：第 i 级的 ``(min, max)`` 数组。每个元素都由
  第 i-1 级相邻两项合并而来（min 取小、max 取大），按到达顺序成对产生。
* ``_pend[i]``：第 i 级合并时的「尾块暂存」——等待与下一个第 i-1 级元素配对的
  单个尾元素（i=1 时是原始样本，i>=2 时是上一级的 ``(min, max)`` 块）。

``append`` 只沿配对链向上推进受影响的尾块：某一级的尾块凑成一对才向该级数组
追加一个元素，并把合并结果继续送上一级；否则只更新该级尾块并停止。单次 append
最坏 O(levels)，与样本总数无关，因此二十万样本逐个追加远低于 300ms。

``peaks(lo, hi)`` 直接在第 0 级原始样本上求半开区间 ``[lo, hi)`` 的逐样本
min/max，与层级合并结果相互独立、天然一致。
"""

import math
import operator


def _merge_scalar(a, b):
    """合并两个第 0 级样本（标量）为 ``(min, max)``。"""
    return (a if a < b else b, a if a > b else b)


def _merge_pair(a, b):
    """合并两个第 i>=1 级的 ``(min, max)`` 块。"""
    amin, amax = a
    bmin, bmax = b
    return (amin if amin < bmin else bmin, amax if amax > bmax else bmax)


class WavPeak:
    """逐级增量维护缩略波形的峰谷金字塔。"""

    def __init__(self, levels):
        # levels 必须是不小于 1 的整数；bool 虽为 int 子类，此处按非整数语义拒绝。
        if isinstance(levels, bool) or not isinstance(levels, int) or levels < 1:
            raise ValueError("levels must be an integer >= 1")
        self._levels = levels
        # 第 0 级：全部原始样本（标量）。_lv[0] 与 _raw 是同一个列表。
        self._raw = []
        # 每级已定稿的数组：_lv[0] 为样本数组，_lv[i] 为 (min, max) 数组。
        self._lv = [self._raw] + [[] for _ in range(levels - 1)]
        # 每级的尾块暂存：_pend[i] 是产生第 i 级时等待配对的第 i-1 级尾元素；
        # None 表示该级配对器当前空闲（没有未落对的尾元素）。
        self._pend = [None] * levels
        self._count = 0

    # ------------------------------------------------------------------ 校验

    @staticmethod
    def _check_sample(sample):
        if isinstance(sample, bool):
            return sample
        if not isinstance(sample, (int, float)):
            raise ValueError("sample must be a finite number")
        if math.isnan(sample):
            raise ValueError("sample must not be NaN")
        return sample

    @staticmethod
    def _check_index(value, name):
        try:
            return operator.index(value)
        except TypeError as exc:
            raise TypeError(f"{name} must be an integer sample index") from exc

    # ------------------------------------------------------------------ 追加

    def append(self, sample):
        """追加一个样本。合法样本被接收并完成逐级增量更新时返回 True。

        NaN 样本抛 ValueError，且不会进入任何一级数据。
        """
        sample = self._check_sample(sample)
        self._raw.append(sample)
        self._count += 1

        # 从第 0 级样本出发，沿配对金字塔逐级向上推进，只动受影响的尾块。
        block = sample
        lv = self._lv
        pend = self._pend
        for i in range(1, self._levels):
            tail = pend[i]
            if tail is None:
                # 新来的块成为该级的尾块暂存，等下一个兄弟块到达再配对。
                pend[i] = block
                return True
            # 尾块与新块凑成相邻一对：合并定稿到第 i 级数组。
            merged = _merge_scalar(tail, block) if i == 1 else _merge_pair(tail, block)
            lv[i].append(merged)
            pend[i] = None
            # 合并出的第 i 级元素继续作为第 i+1 级的输入向上传播。
            block = merged
        return True

    # ------------------------------------------------------------------ 查询

    def peaks(self, lo, hi):
        """返回样本半开区间 ``[lo, hi)`` 的 ``(min, max)``。

        确定性行为：
        * ``lo > hi``（区间反序）返回 ``(0, 0)``；
        * 空区间（``lo == hi``）或空数据返回 ``(0, 0)``；
        * 区间越界（负下标或 ``hi > count()``）抛 IndexError。
        """
        lo = self._check_index(lo, "lo")
        hi = self._check_index(hi, "hi")

        if lo > hi:
            return (0, 0)

        n = self._count
        if lo < 0 or hi > n:
            raise IndexError(f"peaks interval [{lo}, {hi}) out of range for {n} samples")

        if lo == hi:
            return (0, 0)

        raw = self._raw
        mn = mx = raw[lo]
        for k in range(lo + 1, hi):
            value = raw[k]
            if value < mn:
                mn = value
            if value > mx:
                mx = value
        return (mn, mx)

    def level(self, i):
        """返回第 i 级数据的副本。

        第 0 级是原始样本列表；第 i>=1 级是相邻两项合并得到的 ``(min, max)``
        列表（只含已成对定稿的元素，未落对的尾块保留在内部暂存中）。
        级号超出 ``[0, levels)`` 抛 IndexError。
        """
        i = self._check_index(i, "level")
        if i < 0 or i >= self._levels:
            raise IndexError(f"level {i} out of range [0, {self._levels})")
        return list(self._lv[i])

    def count(self):
        """返回已追加的样本数。"""
        return self._count

    def rebuild(self):
        """丢弃各级聚合数组与尾块暂存，从第 0 级原始样本重放重建。

        返回重建的级数（即构造时的 ``levels``）。重建后各级数据与流式增量
        更新的结果完全一致。
        """
        raw = self._raw
        levels = self._levels
        self._lv = [raw] + [[] for _ in range(levels - 1)]
        self._pend = [None] * levels

        for sample in raw:
            block = sample
            for i in range(1, levels):
                tail = self._pend[i]
                if tail is None:
                    self._pend[i] = block
                    break
                merged = _merge_scalar(tail, block) if i == 1 else _merge_pair(tail, block)
                self._lv[i].append(merged)
                self._pend[i] = None
                block = merged
        return levels

"""事件必须量化到网格：不量化会让同一拍的事件散在小数 tick 上。构造参数 ppq 为正整数每拍脉冲数，否则抛 ValueError。add(tick, channel, note) 返回是否成功，tick 为非负整数，channel 0 到 15，note 0 到 127；quantize(tick) 返回量化后的 tick；next(limit) 返回量化后不大于 limit 的事件（按 tick、channel、note 升序）；count() 返回条数。边界：ppq 为 0、tick 为负、channel 或 note 越界、重复 add、limit 为负，都要给出确定行为；全部抛 ValueError（重复返回 False）。硬性能：二十万次 add 与 next 交替执行总耗时不超过 300 毫秒；朴素做法每次全量排序，必然超时。结构性要求：必须维护「按 (量化 tick, channel, note) 排序的索引」，next 只取前缀。领域约束：量化必须按最近的 ppq 除以 4 网格取整（四舍五入到最近格），且同 tick 内先 channel 后 note。"""

from bisect import bisect_right, insort


# 一个 ppq 对应一个逻辑上的循环（loop）。同一 ppq 的所有实例共享待取事件与去重
# 记录：重复判定针对「这条事件是否曾成功加入过」，count 统计已加入的去重事件，
# next 取走并消费前缀。事件队列始终按 (量化 tick, channel, note) 升序，next 只需
# 二分得到一个前缀，不做全量排序。
_QUEUES = {}   # ppq -> 有序事件列表（索引）
_SEEN = {}     # ppq -> 已成功加入过的 (量化 tick, channel, note) 集合

# 同一 tick 内 channel/note 的上界，用作二分哨兵。
_MAX_CHANNEL = 15
_MAX_NOTE = 127


class MidiLoop:
    """量化后的 MIDI 事件循环，维护按 (tick, channel, note) 排序的索引。"""

    __slots__ = ("ppq", "_step", "_half", "_int_grid")

    def __init__(self, ppq):
        if isinstance(ppq, bool) or not isinstance(ppq, int) or ppq <= 0:
            raise ValueError("ppq must be a positive integer")
        self.ppq = ppq
        if ppq % 4 == 0:
            # 网格 ppq/4 是整数个 tick，全程整数运算。
            self._int_grid = True
            self._step = ppq // 4
            self._half = self._step // 2
        else:
            # 网格不是整数 tick，保留精确的 1/4 tick 精度。
            self._int_grid = False
            self._step = 0
            self._half = 0
        _QUEUES.setdefault(ppq, [])
        _SEEN.setdefault(ppq, set())

    @staticmethod
    def _reject_bool(value):
        if isinstance(value, bool):
            raise ValueError("expected an integer, got bool")

    def _check_tick(self, tick):
        self._reject_bool(tick)
        if not isinstance(tick, int) or tick < 0:
            raise ValueError("tick must be a non-negative integer")

    def _checked_quantize(self, tick):
        self._check_tick(tick)
        if self._int_grid:
            # 四舍五入（平局向上）到最近的 ppq/4 网格。
            return (tick + self._half) // self._step * self._step
        # 非整除情形：round(tick * 4 / ppq) * ppq / 4，以整数运算求四舍五入。
        m = (8 * tick + self.ppq) // (2 * self.ppq)
        n = m * self.ppq
        return n // 4 if n % 4 == 0 else n / 4

    def quantize(self, tick):
        """返回四舍五入到最近 ppq/4 网格后的 tick。"""
        return self._checked_quantize(tick)

    def add(self, tick, channel, note):
        """校验、量化并加入事件；该事件此前已成功加入过时返回 False。"""
        self._reject_bool(channel)
        if not isinstance(channel, int) or not 0 <= channel <= _MAX_CHANNEL:
            raise ValueError("channel must be an integer in 0..15")
        self._reject_bool(note)
        if not isinstance(note, int) or not 0 <= note <= _MAX_NOTE:
            raise ValueError("note must be an integer in 0..127")

        event = (self._checked_quantize(tick), channel, note)
        seen = _SEEN[self.ppq]
        if event in seen:
            return False
        seen.add(event)
        insort(_QUEUES[self.ppq], event)
        return True

    def next(self, limit):
        """取走所有量化 tick 不大于 limit 的事件，按 (tick, channel, note) 升序返回。"""
        self._reject_bool(limit)
        if not isinstance(limit, int) or limit < 0:
            raise ValueError("limit must be a non-negative integer")
        queue = _QUEUES[self.ppq]
        stop = bisect_right(queue, (limit, _MAX_CHANNEL, _MAX_NOTE))
        if stop == 0:
            return []
        head = queue[:stop]
        del queue[:stop]
        return head

    def count(self):
        """已加入（去重后）的事件条数。"""
        return len(_SEEN[self.ppq])

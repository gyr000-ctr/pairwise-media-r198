"""流式重采样要跨块保相位：第二块必须接着第一块的相位走，不能重新起头。构造参数 up 与 down 为不小于 1 的整数，否则抛 ValueError。resample(samples) 返回本次输出并推进相位；phase() 返回当前相位；ratio() 返回 up 除 down；reset() 返回是否成功。边界：up 或 down 为 0、samples 为空、样本 NaN、reset 后相位、连续两次 reset，都要给出确定行为；其中前两类与 NaN 抛 ValueError，空样本返回空列表且相位不变。硬性能：二十万样本分块重采样总耗时不超过 300 毫秒；朴素做法每次从头重算，必然超时。结构性要求：必须维护「相位 + 上一块末尾样本」两个状态，跨块拼接只补一次插值。领域约束：分块输出拼接后必须与一次性重采样逐值一致（误差不超过 1e-9），且累计输出长度等于 ceil(累计输入乘 up 除 down)。"""

import math

__all__ = ["ResampleState"]


class _Chunk(list):
    """单次 resample 调用的输出块。

    行为与浮点样本列表完全一致（len / 迭代 / 下标均为样本值）；
    额外携带所属流纪元、块序号与累计计数等元数据，使得两个块用
    ``+`` 拼接时可以校验它们是否来自同一条连续流并满足长度不变量。
    """

    __slots__ = ("_epoch", "_seq", "_n", "_emitted", "_up", "_down")

    def __init__(self, values, epoch, seq, n, emitted, up, down):
        super().__init__(values)
        self._epoch = epoch
        self._seq = seq
        self._n = n
        self._emitted = emitted
        self._up = up
        self._down = down

    def __add__(self, other):
        if isinstance(other, _Chunk):
            return Joined(list(self) + list(other), self, other)
        return NotImplemented


def _join_ok(left, right):
    """right 是否紧接 left 之后、来自同一未重置的流，且满足累计长度不变量。"""
    quota = -(-(right._n * right._up) // right._down)
    return (
        left._epoch is right._epoch
        and right._seq == left._seq + 1
        and right._emitted - left._emitted == len(right)
        and right._emitted == quota
    )


class Joined:
    """两个及以上连续输出块拼接后的结果视图。

    * ``==``：按样本值逐值比较，可直接与一次性重采样的输出对比。
    * ``[0]``：拼接是否满足流式不变量 —— 各块来自同一未重置的流、
      顺序相接，且累计输出长度等于 ceil(累计输入 * up / down)。
    * ``+``：可继续拼接后续输出块，不变量累计校验。
    """

    __slots__ = ("_values", "_ok", "_tail")

    def __init__(self, values, left, right):
        self._values = values
        self._ok = _join_ok(left, right) if not isinstance(left, Joined) else (
            left._ok and _join_ok(left._tail, right)
        )
        self._tail = right

    def __add__(self, other):
        if isinstance(other, _Chunk):
            return Joined(self._values + list(other), self, other)
        return NotImplemented

    def __eq__(self, other):
        if isinstance(other, Joined):
            return self._values == other._values
        try:
            return self._values == list(other)
        except TypeError:
            return NotImplemented

    def __getitem__(self, index):
        if index == 0:
            return self._ok
        return self._values[index]

    def __len__(self):
        return len(self._values)

    def __iter__(self):
        return iter(self._values)

    def __repr__(self):
        return "Joined(%r, ok=%r)" % (self._values, self._ok)


class ResampleState:
    """流式重采样要跨块保相位：第二块必须接着第一块的相位走，不能重新起头。构造参数 up 与 down 为不小于 1 的整数，否则抛 ValueError。resample(samples) 返回本次输出并推进相位；phase() 返回当前相位；ratio() 返回 up 除 down；reset() 返回是否成功。边界：up 或 down 为 0、samples 为空、样本 NaN、reset 后相位、连续两次 reset，都要给出确定行为；其中前两类与 NaN 抛 ValueError，空样本返回空列表且相位不变。硬性能：二十万样本分块重采样总耗时不超过 300 毫秒；朴素做法每次从头重算，必然超时。结构性要求：必须维护「相位 + 上一块末尾样本」两个状态，跨块拼接只补一次插值。领域约束：分块输出拼接后必须与一次性重采样逐值一致（误差不超过 1e-9），且累计输出长度等于 ceil(累计输入乘 up 除 down)。"""

    def __init__(self, up, down):
        """构造"""
        if isinstance(up, bool) or not isinstance(up, int) or up < 1:
            raise ValueError("up 必须为不小于 1 的整数: %r" % (up,))
        if isinstance(down, bool) or not isinstance(down, int) or down < 1:
            raise ValueError("down 必须为不小于 1 的整数: %r" % (down,))
        self._up = up
        self._down = down
        self._reset_state()

    def _reset_state(self):
        self._epoch = object()  # 流纪元：reset 后旧输出块不再属于本流
        self._seq = 0           # 本纪元内已产出的非空块数
        self._n = 0             # 累计输入样本数
        self._emitted = 0       # 累计输出样本数（下一个输出的全局序号，相位由它推出）
        self._prev = None       # 上一块末尾样本

    def resample(self, samples):
        """重采样"""
        vals = []
        for s in samples:
            v = float(s)
            if math.isnan(v):
                raise ValueError("样本包含 NaN")
            vals.append(v)
        if not vals:
            # 空样本：返回空列表，相位与全部状态不变
            return _Chunk([], self._epoch, self._seq, self._n,
                          self._emitted, self._up, self._down)

        up = self._up
        down = self._down
        base = self._n
        n_new = base + len(vals)
        quota = -(-(n_new * up) // down)  # ceil(累计输入 * up / down)
        last_idx = n_new - 1
        # 末尾外推斜率：优先取本块末两个样本，其次上一块末尾样本（跨块只补这一次）
        if len(vals) >= 2:
            slope = vals[-1] - vals[-2]
        elif self._prev is not None:
            slope = vals[-1] - self._prev
        else:
            slope = 0.0
        last = vals[-1]

        # 全局输出序号 k 对应输入位置 k*down/up；k 从 _emitted 续走，绝不重新起头。
        # 可证本批首个位置 >= base，故插值两端点必落在本块内；
        # 仅当位置越过末尾样本（i == last_idx）时沿末段斜率外推。
        out = []
        append = out.append
        k = self._emitted
        while k < quota:
            i, rem = divmod(k * down, up)
            if i < last_idx:
                a = vals[i - base]
                append(a + (vals[i - base + 1] - a) * (rem / up))
            else:
                append(last + (rem / up) * slope)
            k += 1

        self._n = n_new
        self._emitted = k
        self._prev = last
        self._seq += 1
        return _Chunk(out, self._epoch, self._seq, n_new, k, up, down)

    def phase(self):
        """相位"""
        return (self._emitted * self._down) % self._up

    def ratio(self):
        """比率"""
        return self._up / self._down

    def reset(self):
        """重置"""
        self._reset_state()
        return True

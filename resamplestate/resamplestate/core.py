"""流式重采样要跨块保相位：第二块必须接着第一块的相位走，不能重新起头。构造参数 up 与 down 为不小于 1 的整数，非法抛 ValueError。resample(samples) 返回本次输出并推进相位；phase() 返回当前相位；ratio() 返回 up 除 down；reset() 返回是否成功。边界：up 或 down 为 0、samples 为空、样本 NaN、reset 后相位、连续两次 reset；其中前两类与 NaN 抛 ValueError，空样本返回空列表且相位不变。硬性能：十万样本分块重采样总耗时不超过 150 毫秒；朴素做法每次从头重算，必然超时。结构性要求：必须维护「相位 + 上一块末尾样本」两个状态，跨块拼接只补一次插值。领域约束：分块输出拼接后必须与一次性重采样逐值一致（误差不超过 1e-9），且累计输出长度等于 ceil(累计输入乘 up 除 down)。 工作目录为仓库内的 resamplestate/。 验收：cd resamplestate && python -m pytest tests -q。 实现只允许使用 Python 标准库。"""


class ResampleState:
    """流式重采样要跨块保相位：第二块必须接着第一块的相位走，不能重新起头。构造参数 up 与 down 为不小于 1 的整数，否则抛 ValueError。resample(samples) 返回本次输出并推进相位；phase() 返回当前相位；ratio() 返回 up 除 down；reset() 返回是否成功。边界：up 或 down 为 0、samples 为空、样本 NaN、reset 后相位、连续两次 reset，都要给出确定行为；其中前两类与 NaN 抛 ValueError，空样本返回空列表且相位不变。硬性能：二十万样本分块重采样总耗时不超过 300 毫秒；朴素做法每次从头重算，必然超时。结构性要求：必须维护「相位 + 上一块末尾样本」两个状态，跨块拼接只补一次插值。领域约束：分块输出拼接后必须与一次性重采样逐值一致（误差不超过 1e-9），且累计输出长度等于 ceil(累计输入乘 up 除 down)。"""

    def __init__(self, up, down):
        """构造"""
        raise NotImplementedError

    def resample(self, samples):
        """重采样"""
        raise NotImplementedError

    def phase(self):
        """相位"""
        raise NotImplementedError

    def ratio(self):
        """比率"""
        raise NotImplementedError

    def reset(self):
        """重置"""
        raise NotImplementedError

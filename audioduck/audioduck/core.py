"""侧链闪避要沿树传下去：父总线被触发，所有后代增益都要按深度压。add_bus(bid, parent, gain) 返回是否成功，gain 为 (0,2] 内有限数；trigger(bid, depth) 返回是否成功，depth 为 [0,1] 内有限数。chain_gain(bid) 返回该总线的实际链增益；ducks() 返回当前被闪避的总线数；release(bid) 返回是否成功。边界：bid 为空串、重复 add、父未登记、成环、gain 或 depth 越界、release 未触发总线；其中空串、成环、越界抛 ValueError，父未登记抛 KeyError，重复 add 返回 False。硬性能：十万总线求一次链增益总耗时不超过 150 毫秒；朴素做法每次重走全链，必然超时。结构性要求：必须维护「总线→(父, 增益)」表 + 链增益缓存 + 闪避标记，查询命中缓存。领域约束：链增益必须等于沿父链的增益连乘再乘上所有被触发祖先的（1 减 depth）之积，release 后必须还原。 工作目录为仓库内的 audioduck/。 验收：cd audioduck && python -m pytest tests -q。 实现只允许使用 Python 标准库。"""


class AudioDuck:
    """侧链闪避要沿树传下去：父总线被触发，所有后代增益都要按深度压。构造参数 无；add_bus(bid, parent, gain) 返回是否成功，gain 为 (0,2] 内有限数；trigger(bid, depth) 返回是否成功，depth 为 [0,1] 内有限数。chain_gain(bid) 返回该总线的实际链增益；ducks() 返回当前被闪避的总线数；release(bid) 返回是否成功。边界：bid 为空串、重复 add、父未登记、成环、gain 或 depth 越界、release 未触发总线，都要给出确定行为；其中空串、成环、越界抛 ValueError，父未登记抛 KeyError，重复 add 返回 False。硬性能：十万总线求一次链增益总耗时不超过 300 毫秒；朴素做法每次重走全链，必然超时。结构性要求：必须维护「总线→(父, 增益)」表 + 链增益缓存 + 闪避标记，查询命中缓存。领域约束：链增益必须等于沿父链的增益连乘再乘上所有被触发祖先的（1 减 depth）之积，release 后必须还原。"""

    def __init__(self):
        """构造"""
        raise NotImplementedError

    def add_bus(self, bid, parent, gain):
        """登记总线"""
        raise NotImplementedError

    def trigger(self, bid, depth):
        """触发闪避"""
        raise NotImplementedError

    def chain_gain(self, bid):
        """链增益"""
        raise NotImplementedError

    def ducks(self):
        """闪避数"""
        raise NotImplementedError

    def release(self, bid):
        """解除"""
        raise NotImplementedError

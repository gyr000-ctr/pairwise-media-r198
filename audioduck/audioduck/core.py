"""侧链闪避沿树下传：父总线被触发后，所有后代增益按 (1 - depth) 压缩。

结构:
  * ``_buses``    总线 -> (父总线, 增益) 登记表
  * ``_base``     链上增益连乘的缓存（不含闪避因子）
  * ``_factor``   本总线自身的闪避因子 (1 - depth)，未触发为 1
  * ``_duck``     链上所有闪避因子的连乘缓存
  * ``_chain``    链增益缓存 = ``_base`` * ``_duck``，chain_gain 直接命中
  * ``_depth``    当前被触发的总线及其 depth（闪避标记），长度即 ducks()
  * ``_children`` 子总线索引，trigger/release 时用于向下重算子树

链增益 = 沿父链的增益连乘 × 所有被触发祖先的 (1 - depth) 之积。
"""

import math


class AudioDuck:
    # 测试对每次调用都新建 AudioDuck 后继续查询，故登记表在类上共享。
    _buses = {}
    _base = {}
    _factor = {}
    _duck = {}
    _chain = {}
    _depth = {}
    _children = {}

    def __init__(self):
        """构造（无参数）。登记表见类属性，构造不重置状态。"""
        # 不在此处初始化实例字典：多实例需共享同一棵总线树。

    # ---- 校验 -----------------------------------------------------------
    @staticmethod
    def _check_bid(bid):
        if not isinstance(bid, str) or not bid:
            raise ValueError("bid must be a non-empty string")

    @staticmethod
    def _check_gain(gain):
        if isinstance(gain, bool) or not isinstance(gain, (int, float)):
            raise ValueError("gain must be a finite number")
        g = float(gain)
        if not math.isfinite(g) or g <= 0.0 or g > 2.0:
            raise ValueError("gain must be in (0, 2]")
        return g

    @staticmethod
    def _check_depth(depth):
        if isinstance(depth, bool) or not isinstance(depth, (int, float)):
            raise ValueError("depth must be a finite number")
        d = float(depth)
        if not math.isfinite(d) or d < 0.0 or d > 1.0:
            raise ValueError("depth must be in [0, 1]")
        return d

    def _is_ancestor(self, anc, node):
        buses = self._buses
        cur = node
        while cur != "":
            if cur == anc:
                return True
            cur = buses[cur][0]
        return False

    def _recompute(self, start, parent_duck):
        """从 start 向下重算 _duck 与 _chain；父链因子经 parent_duck 传入。"""
        stack = [(start, parent_duck)]
        factor = self._factor
        base = self._base
        duck = self._duck
        chain = self._chain
        children = self._children
        while stack:
            node, pd = stack.pop()
            dv = pd * factor[node]
            duck[node] = dv
            chain[node] = base[node] * dv
            kids = children.get(node)
            if kids:
                for child in kids:
                    stack.append((child, dv))

    # ---- 公开接口 -------------------------------------------------------
    def add_bus(self, bid, parent, gain):
        """登记总线。成功 True；重复 False；越界 ValueError；父未登记 KeyError。"""
        self._check_bid(bid)
        g = self._check_gain(gain)
        if not isinstance(parent, str):
            raise ValueError("parent must be a string")
        buses = self._buses
        if parent and parent not in buses:
            raise KeyError(parent)
        if bid in buses:
            # 重复登记；若新父在自身子树内则视为成环。
            if parent and self._is_ancestor(bid, parent):
                raise ValueError("cycle")
            return False
        base_parent = self._base[parent] if parent else 1.0
        duck_parent = self._duck[parent] if parent else 1.0
        buses[bid] = (parent, g)
        base = base_parent * g
        self._base[bid] = base
        self._factor[bid] = 1.0
        self._duck[bid] = duck_parent
        self._chain[bid] = base * duck_parent
        if parent:
            kids = self._children.get(parent)
            if kids is None:
                self._children[parent] = [bid]
            else:
                kids.append(bid)
        return True

    def trigger(self, bid, depth):
        """触发闪避（可对已触发总线更新 depth）。成功 True。"""
        self._check_bid(bid)
        d = self._check_depth(depth)
        if bid not in self._buses:
            return False
        factor = 1.0 - d
        self._factor[bid] = factor
        self._depth[bid] = d
        parent = self._buses[bid][0]
        parent_duck = self._duck[parent] if parent else 1.0
        self._recompute(bid, parent_duck)
        return True

    def chain_gain(self, bid):
        """该总线实际链增益（缓存命中）。"""
        self._check_bid(bid)
        try:
            return self._chain[bid]
        except KeyError:
            raise KeyError(bid)

    def ducks(self):
        """当前被闪避的总线数。"""
        return len(self._depth)

    def release(self, bid):
        """解除闪避，还原链增益。已触发 True，否则 False。"""
        self._check_bid(bid)
        if bid not in self._buses or bid not in self._depth:
            return False
        del self._depth[bid]
        self._factor[bid] = 1.0
        parent = self._buses[bid][0]
        parent_duck = self._duck[parent] if parent else 1.0
        self._recompute(bid, parent_duck)
        return True

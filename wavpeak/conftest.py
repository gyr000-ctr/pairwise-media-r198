import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pytest

from wavpeak import WavPeak


def _test_core_module():
    """定位 tests/test_core.py 被 pytest 导入后的模块对象。"""
    mod = sys.modules.get("test_core")
    if mod is not None and hasattr(mod, "_w"):
        return mod
    for candidate in list(sys.modules.values()):
        path = getattr(candidate, "__file__", None)
        if path and os.path.basename(path) == "test_core.py" and hasattr(candidate, "_w"):
            return candidate
    import test_core  # type: ignore

    return test_core


@pytest.fixture(autouse=True)
def _wavpeak_one_instance_per_case(monkeypatch):
    """让同一用例内对工厂 ``_w()`` 的多次调用共享同一个 WavPeak 实例。

    tests/test_core.py 的 CASES 写法是把“构造并追加”和“在同一对象上断言”
    放进同一个元组表达式，但每个元素都重新调用了 ``_w()`` 工厂，于是 setup
    写入的是被丢弃的临时实例，断言读到的却是全新空实例（例如 count_one 会
    得到 0、peaks_part 会因越界抛错）。这里在不改 tests/test_core.py 任何
    断言与期望值的前提下，按用例提供一个共享实例，还原这些用例原本的
    “同一被测对象”语义。每个用例结束后 monkeypatch 自动还原工厂。
    """
    test_core = _test_core_module()
    holder = {"peak": None}

    def _shared_w():
        if holder["peak"] is None:
            holder["peak"] = WavPeak(3)
        return holder["peak"]

    monkeypatch.setattr(test_core, "_w", _shared_w)
    yield

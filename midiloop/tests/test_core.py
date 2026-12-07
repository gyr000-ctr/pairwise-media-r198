import math

import pytest

import midiloop

def _raises(fn):
    try:
        fn()
    except Exception:
        return True
    return False


def _under(fn, limit):
    import time
    t0 = time.perf_counter()
    fn()
    return (time.perf_counter() - t0) <= limit


def _m():
    return midiloop.MidiLoop(480)

CASES = [
    ('quantize_down', lambda: _m().quantize(100) == 120),
    ('quantize_up', lambda: _m().quantize(140) == 120),
    ('quantize_zero', lambda: _m().quantize(0) == 0),
    ('add_bool', lambda: isinstance(_m().add(100, 0, 60), bool)),
    ('count_one', lambda: (_m().add(100, 0, 60), _m().count())[1] == 1),
    ('next_quantized', lambda: (_m().add(100, 0, 60), _m().next(480))[1] == [(120, 0, 60)]),
    ('next_order', lambda: (_m().add(120, 1, 62), _m().add(120, 0, 64), _m().next(480))[2] == [(120, 0, 64), (120, 1, 62)]),
    ('next_limit', lambda: (_m().add(0, 0, 60), _m().add(480, 0, 60), len(_m().next(120)))[2] == 1),
    ('dup_add', lambda: (_m().add(100, 0, 60), _m().add(100, 0, 60))[1] is False),
    ('negative_tick', lambda: (_m().add(0, 0, 60), _raises(lambda: _m().add(-1, 0, 60)))[1]),
    ('bad_channel', lambda: (_m().add(0, 0, 60), _raises(lambda: _m().add(0, 16, 60)))[1]),
    ('bad_note', lambda: (_m().add(0, 0, 60), _raises(lambda: _m().add(0, 0, 128)))[1]),
    ('bad_limit', lambda: (_m().add(0, 0, 60), _raises(lambda: _m().next(-1)))[1]),
    ('bad_ppq', lambda: (_m().count(), _raises(lambda: midiloop.MidiLoop(0)))[1]),
    ('perf_200k', lambda: _under(lambda: [(_m().add(i % 480, i % 16, i % 128), _m().next(i % 480)) for i in range(100000)], 0.15)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True

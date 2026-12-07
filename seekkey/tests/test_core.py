import math

import pytest

import seekkey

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


def _s():
    return seekkey.SeekKey()

CASES = [
    ('add_bool', lambda: isinstance(_s().add_key(0.0, 0.0), bool)),
    ('size_one', lambda: (_s().add_key(0.0, 0.0), _s().size())[1] == 1),
    ('seek_exact', lambda: (_s().add_key(100.0, 1.0), _s().add_key(200.0, 2.0), _s().seek(2.0))[2] == 200.0),
    ('seek_between', lambda: (_s().add_key(100.0, 1.0), _s().add_key(200.0, 2.0), _s().seek(1.5))[2] == 100.0),
    ('seek_before', lambda: (_s().add_key(100.0, 1.0), _s().seek(0.5))[1] == -1),
    ('next_key', lambda: (_s().add_key(100.0, 1.0), _s().add_key(200.0, 2.0), _s().next_key(100.0))[2] == 200.0),
    ('next_key_mid', lambda: (_s().add_key(100.0, 1.0), _s().add_key(200.0, 2.0), _s().next_key(150.0))[2] == 200.0),
    ('next_key_end', lambda: (_s().add_key(100.0, 1.0), _s().next_key(100.0))[1] == -1),
    ('key_alignment', lambda: (_s().add_key(100.0, 1.0), _s().add_key(200.0, 2.0), _s().seek(1.9))[2] == 100.0),
    ('regress_offset', lambda: (_s().add_key(100.0, 1.0), _raises(lambda: _s().add_key(50.0, 2.0)))[1]),
    ('regress_time', lambda: (_s().add_key(100.0, 1.0), _raises(lambda: _s().add_key(200.0, 0.5)))[1]),
    ('negative', lambda: (_s().add_key(0.0, 0.0), _raises(lambda: _s().add_key(-1.0, 1.0)))[1]),
    ('nan_value', lambda: (_s().add_key(0.0, 0.0), _raises(lambda: _s().add_key(1.0, float('nan'))))[1]),
    ('empty_seek', lambda: _s().seek(1.0) == -1),
    ('perf_200k', lambda: _under(lambda: ([_s().add_key(float(i * 10), float(i)) for i in range(1000)] and [_s().next_key(_s().seek(float(i % 900))) for i in range(100000)] and 1), 0.15)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True

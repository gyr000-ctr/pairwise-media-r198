import math

import pytest

import wavpeak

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


def _w():
    return wavpeak.WavPeak(3)

CASES = [
    ('append_bool', lambda: isinstance(_w().append(1.0), bool)),
    ('count_one', lambda: (_w().append(1.0), _w().count())[1] == 1),
    ('level0_grows', lambda: (_w().append(1.0), _w().append(-2.0), len(_w().level(0)))[2] == 2),
    ('level1_pair', lambda: ([_w().append(1.0), _w().append(-2.0)], _w().level(1)[0])[1] == (-2.0, 1.0)),
    ('peaks_full', lambda: ([_w().append(1.0), _w().append(-2.0), _w().append(3.0)], _w().peaks(0, 3))[1] == (-2.0, 3.0)),
    ('peaks_part', lambda: ([_w().append(1.0), _w().append(-2.0)], _w().peaks(0, 1))[1] == (1.0, 1.0)),
    ('peaks_empty', lambda: _w().peaks(0, 0) == (0, 0)),
    ('peaks_reverse', lambda: ([_w().append(1.0), _w().append(2.0)], _w().peaks(2, 1))[1] == (0, 0)),
    ('rebuild_int', lambda: ([_w().append(1.0)], isinstance(_w().rebuild(), int))[1]),
    ('nan_sample', lambda: (_w().append(1.0), _raises(lambda: _w().append(float('nan'))))[1]),
    ('bad_levels', lambda: (_w().count(), _raises(lambda: wavpeak.WavPeak(0)))[1]),
    ('peaks_oob', lambda: ([_w().append(1.0)], _raises(lambda: _w().peaks(0, 99)))[1]),
    ('count_after', lambda: ([_w().append(float(i % 7)) for i in range(10)], _w().count())[1] == 10),
    ('monotone_levels', lambda: ([_w().append(float(i % 9)) for i in range(32)], len(_w().level(2)))[1] == 8),
    ('perf_200k', lambda: _under(lambda: ([_w().append(float(i % 97)) for i in range(100000)] and [_w().peaks(0, 100000)] and 1), 0.15)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True

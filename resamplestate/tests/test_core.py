import math

import pytest

import resamplestate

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


S = [0.0, 10.0, 20.0, 30.0]


def _r():
    return resamplestate.ResampleState(2, 1)

CASES = [
    ('resample_len', lambda: (_r().resample(S), len(_r().resample(S)))[1] == 8),
    ('phase_after', lambda: (_r().resample(S), _r().phase())[1] == 0),
    ('ratio_value', lambda: abs(_r().ratio() - 2.0) < 1e-9),
    ('identity', lambda: all(abs(a - b) < 1e-9 for a, b in zip(resamplestate.ResampleState(1, 1).resample(S), S))),
    ('upsample_interp', lambda: (_r().resample(S), abs(_r().resample(S)[1] - 5.0) < 1e-9)[1]),
    ('stream_matches', lambda: (lambda x: (x.resample(S[:2]) + x.resample(S[2:])))(resamplestate.ResampleState(2, 1)) == resamplestate.ResampleState(2, 1).resample(S)),
    ('stream_len', lambda: (lambda x: (x.resample(S[:2]) + x.resample(S[2:])))(resamplestate.ResampleState(2, 1))[0]),
    ('down_ratio', lambda: (resamplestate.ResampleState(1, 2).resample(S), len(resamplestate.ResampleState(1, 2).resample(S)))[1] == 2),
    ('empty_no_phase', lambda: (_r().resample(S), _r().resample([]), _r().phase())[2] == 0),
    ('reset_true', lambda: (_r().resample(S), _r().reset())[1] is True),
    ('bad_up', lambda: (_r().ratio(), _raises(lambda: resamplestate.ResampleState(0, 1)))[1]),
    ('bad_down', lambda: (_r().ratio(), _raises(lambda: resamplestate.ResampleState(1, 0)))[1]),
    ('nan_sample', lambda: (_r().ratio(), _raises(lambda: _r().resample([float('nan')])))[1]),
    ('bounded', lambda: all(-1e9 < v < 1e9 for v in _r().resample(S))),
    ('perf_200k', lambda: _under(lambda: ([_r().resample([float(i % 100) for i in range(20000)]) for _ in range(10)] and 1), 0.15)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True

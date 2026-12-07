import math

import pytest

import audioduck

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


def _a():
    return audioduck.AudioDuck()

CASES = [
    ('add_bool', lambda: isinstance(_a().add_bus('m', '', 1.0), bool)),
    ('root_gain', lambda: (_a().add_bus('m', '', 1.0), _a().chain_gain('m'))[1] == 1.0),
    ('child_gain', lambda: (_a().add_bus('m', '', 1.0), _a().add_bus('s', 'm', 0.5), _a().chain_gain('s'))[2] == 0.5),
    ('duck_parent', lambda: (_a().add_bus('m', '', 1.0), _a().add_bus('s', 'm', 0.5), _a().trigger('m', 0.5), abs(_a().chain_gain('s') - 0.25) < 1e-9)[3]),
    ('duck_self', lambda: (_a().add_bus('m', '', 1.0), _a().trigger('m', 0.5), abs(_a().chain_gain('m') - 0.5) < 1e-9)[2]),
    ('ducks_count', lambda: (_a().add_bus('m', '', 1.0), _a().trigger('m', 0.5), _a().ducks())[2] == 1),
    ('release_restore', lambda: (_a().add_bus('m', '', 1.0), _a().trigger('m', 0.5), _a().release('m'), _a().chain_gain('m'))[3] == 1.0),
    ('release_unknown', lambda: (_a().add_bus('m', '', 1.0), _a().release('m'))[1] is False),
    ('chain_two', lambda: (_a().add_bus('m', '', 1.0), _a().add_bus('a', 'm', 0.5), _a().add_bus('b', 'a', 0.5), abs(_a().chain_gain('b') - 0.25) < 1e-9)[3]),
    ('dup_add', lambda: (_a().add_bus('m', '', 1.0), _a().add_bus('m', '', 1.0))[1] is False),
    ('empty_bid', lambda: (_a().add_bus('m', '', 1.0), _raises(lambda: _a().add_bus('', '', 1.0)))[1]),
    ('bad_gain', lambda: (_a().add_bus('m', '', 1.0), _raises(lambda: _a().add_bus('a', 'm', 0.0)))[1]),
    ('unknown_parent', lambda: (_a().add_bus('m', '', 1.0), _raises(lambda: _a().add_bus('a', 'zz', 1.0)))[1]),
    ('cycle', lambda: (_a().add_bus('m', '', 1.0), _a().add_bus('a', 'm', 1.0), _raises(lambda: _a().add_bus('m', 'a', 1.0)))[2]),
    ('perf_100k', lambda: _under(lambda: ([_a().add_bus('b%d' % i, 'b%d' % (i - 1) if i else '', 1.0) for i in range(100000)] and [_a().chain_gain('b99999')] and 1), 0.15)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import cpabe  # noqa: E402


def test_strategies_decrypt_and_counts_match():
    rng = random.Random(7)
    pk, mk = cpabe.setup(rng)
    root = cpabe.random_tree(4, rng, universe=2)
    S = cpabe.random_key_attrs(root, rng)
    sk = cpabe.keygen(mk, S, rng)
    msg = cpabe.random_message(rng)
    ct = cpabe.encrypt(pk, msg, root, rng)
    for name, fn in cpabe.STRATEGIES.items():
        ops = cpabe.Ops()
        assert fn(sk, ct, root, ops) == msg, name
        assert dict(ops.c) == {k: v for k, v in cpabe.COUNTERS[name](root, S).items() if v}, name


def test_naive_counter_on_discarded_subtree():
    rng = random.Random(2001)
    pk, mk = cpabe.setup(rng)
    root = cpabe.random_tree(5, rng, universe=2)
    S = cpabe.random_key_attrs(root, rng)
    sk = cpabe.keygen(mk, S, rng)
    msg = cpabe.random_message(rng)
    ct = cpabe.encrypt(pk, msg, root, rng)
    ops = cpabe.Ops()
    assert cpabe.decrypt_naive(sk, ct, root, ops) == msg
    assert ops.c["exp_gt"] == cpabe.count_naive(root, S)["exp_gt"]


def test_count_identities():
    rng = random.Random(1)
    for n in (5, 20, 60):
        root = cpabe.random_tree(n, rng)
        S = cpabe.random_key_attrs(root, rng)
        if S is None:
            continue
        nv, fl, mg = (cpabe.COUNTERS[k](root, S) for k in ("naive", "flatten", "merge"))
        assert fl["pairing"] <= nv["pairing"]
        assert fl["exp_gt"] <= nv["exp_gt"]
        assert mg["pairing"] <= fl["pairing"]
        assert len(cpabe.leaves(root)) == n

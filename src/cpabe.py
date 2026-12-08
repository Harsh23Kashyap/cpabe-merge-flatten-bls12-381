"""CP-ABE (Bethencourt, Sahai, Waters, S&P 2007, Section 4.2) on BLS12-381 with three decryption strategies.

Asymmetric placement: h, C, C_y, D'_j in G1; g2, H(j), D, D_j, C'_y in G2.
e(C, D) pairs G1 with G2, and each leaf pairs D_j (G2) with C_y (G1) and C'_y (G2) with D'_j (G1).
"""
import hashlib
from collections import Counter

from py_ecc.bls.hash_to_curve import hash_to_G2
from py_ecc.optimized_bls12_381 import G1, G2, FQ12, add, curve_order, multiply, pairing

R = curve_order
DST = b"CPABE-REPRO-H2G2"


class Ops:
    def __init__(self):
        self.c = Counter()

    def pair(self, q2, p1):
        self.c["pairing"] += 1
        return pairing(q2, p1)

    def exp1(self, p, k):
        self.c["exp_g1"] += 1
        return multiply(p, k % R)

    def exp2(self, p, k):
        self.c["exp_g2"] += 1
        return multiply(p, k % R)

    def expt(self, x, k):
        self.c["exp_gt"] += 1
        return x ** (k % R)


def H(attr):
    return hash_to_G2(attr.encode(), DST, hashlib.sha256)


class Node:
    def __init__(self):
        self.children = []
        self.k = 1
        self.attr = None

    def is_leaf(self):
        return not self.children


def leaves(node):
    if node.is_leaf():
        return [node]
    return [l for c in node.children for l in leaves(c)]


def random_tree(n_leaves, rng, universe=None):
    """Paper's generator: add a child to a uniformly chosen node until the tree has n_leaves leaves,
    then a uniform threshold in [1, #children] per internal node. Leaf attributes are drawn with
    replacement from a universe of size `universe` (default n_leaves); the paper does not state this rule."""
    root = Node()
    nodes = [root]
    while sum(1 for x in nodes if x.is_leaf()) < n_leaves:
        parent = rng.choice(nodes)
        child = Node()
        parent.children.append(child)
        nodes.append(child)
    u = universe or n_leaves
    for x in nodes:
        if x.is_leaf():
            x.attr = f"a{rng.randrange(u)}"
        else:
            x.k = rng.randint(1, len(x.children))
    return root


def satisfied(node, S):
    if node.is_leaf():
        return node.attr in S
    return sum(satisfied(c, S) for c in node.children) >= node.k


def random_key_attrs(root, rng, max_tries=20000):
    """Paper: random subsets of the leaf attributes, rejection-sampled until one satisfies the tree."""
    attrs = sorted({l.attr for l in leaves(root)})
    for _ in range(max_tries):
        S = {a for a in attrs if rng.random() < 0.5}
        if satisfied(root, S):
            return S
    return None


def lagrange(i, xs):
    num, den = 1, 1
    for j in xs:
        if j != i:
            num = num * (-j) % R
            den = den * (i - j) % R
    return num * pow(den, -1, R) % R


def min_cover(node, S):
    """Fewest satisfied leaves under node, as (count, chosen child index list per node); None if unsatisfied."""
    if node.is_leaf():
        return (1, {}) if node.attr in S else None
    opts = []
    for idx, c in enumerate(node.children, start=1):
        r = min_cover(c, S)
        if r is not None:
            opts.append((r[0], idx, r[1]))
    if len(opts) < node.k:
        return None
    opts.sort(key=lambda t: (t[0], t[1]))
    pick = opts[: node.k]
    choice = {id(node): sorted(p[1] for p in pick)}
    for p in pick:
        choice.update(p[2])
    return sum(p[0] for p in pick), choice


def flatten_coeffs(root, S):
    """Leaf -> product of Lagrange coefficients along its path, over the minimal satisfying subtree."""
    _, choice = min_cover(root, S)
    out = []

    def walk(node, z):
        if node.is_leaf():
            out.append((node, z))
            return
        xs = choice[id(node)]
        for i in xs:
            walk(node.children[i - 1], z * lagrange(i, xs) % R)

    walk(root, 1)
    return out


# Operation counts without group arithmetic, for large trees.

def count_naive(root, S):
    """Literal recursive DecryptNode: every matched leaf is paired, and every satisfied internal node
    raises its first k satisfied children to their Lagrange coefficients, including in subtrees later discarded."""
    matched = sum(1 for l in leaves(root) if l.attr in S)

    def exps(node):
        if node.is_leaf():
            return 0
        inner = sum(exps(c) for c in node.children)
        return inner + (node.k if satisfied(node, S) else 0)

    return {"pairing": 2 * matched + 1, "exp_gt": exps(root), "exp_g1": 0, "exp_g2": 0}


def count_flatten(root, S):
    n_l = min_cover(root, S)[0]
    return {"pairing": 2 * n_l + 1, "exp_gt": n_l, "exp_g1": 0, "exp_g2": 0}


def count_merge(root, S):
    used = [l.attr for l, _ in flatten_coeffs(root, S)]
    cnt = Counter(used)
    m = len(cnt)
    m_shared = sum(v for v in cnt.values() if v > 1)
    return {"pairing": 2 * m + 1, "exp_gt": len(used) - m_shared, "exp_g1": m_shared, "exp_g2": m_shared}


def cost(counts, unit):
    return sum(counts[k] * unit[k] for k in ("pairing", "exp_g1", "exp_g2", "exp_gt"))


# Real scheme.

def setup(rng):
    alpha, beta = rng.randrange(1, R), rng.randrange(1, R)
    pk = {"h": multiply(G1, beta), "egg_alpha": pairing(G2, G1) ** alpha}
    mk = {"beta": beta, "g2_alpha": multiply(G2, alpha)}
    return pk, mk


def keygen(mk, S, rng):
    r = rng.randrange(1, R)
    g2r = multiply(G2, r)
    D = multiply(add(mk["g2_alpha"], g2r), pow(mk["beta"], -1, R))
    parts = {}
    for j in sorted(S):
        rj = rng.randrange(1, R)
        parts[j] = (add(g2r, multiply(H(j), rj)), multiply(G1, rj))
    return {"D": D, "parts": parts}


def encrypt(pk, msg, root, rng):
    s = rng.randrange(1, R)
    leaf_ct = {}

    def share(node, secret):
        if node.is_leaf():
            leaf_ct[id(node)] = (multiply(G1, secret), multiply(H(node.attr), secret))
            return
        coeffs = [secret] + [rng.randrange(R) for _ in range(node.k - 1)]
        for idx, c in enumerate(node.children, start=1):
            share(c, sum(a * pow(idx, e, R) for e, a in enumerate(coeffs)) % R)

    share(root, s)
    return {"Ct": msg * pk["egg_alpha"] ** s, "C": multiply(pk["h"], s), "leaf": leaf_ct}


def _leaf_value(ops, sk, ct, leaf):
    Dj, Dpj = sk["parts"][leaf.attr]
    Cy, Cpy = ct["leaf"][id(leaf)]
    return ops.pair(Dj, Cy) * ops.pair(Cpy, Dpj).inv()


def _finish(ops, sk, ct, A):
    return ct["Ct"] * A * ops.pair(sk["D"], ct["C"]).inv()


def decrypt_naive(sk, ct, root, ops):
    def node_val(node):
        if node.is_leaf():
            return _leaf_value(ops, sk, ct, node) if node.attr in sk["parts"] else None
        vals = [(i, node_val(c)) for i, c in enumerate(node.children, start=1)]
        good = [(i, v) for i, v in vals if v is not None][: node.k]
        if len(good) < node.k:
            return None
        xs = [i for i, _ in good]
        acc = FQ12.one()
        for i, v in good:
            acc = acc * ops.expt(v, lagrange(i, xs))
        return acc

    return _finish(ops, sk, ct, node_val(root))


def decrypt_flatten(sk, ct, root, ops):
    A = FQ12.one()
    for leaf, z in flatten_coeffs(root, set(sk["parts"])):
        A = A * ops.expt(_leaf_value(ops, sk, ct, leaf), z)
    return _finish(ops, sk, ct, A)


def decrypt_merge(sk, ct, root, ops):
    groups = {}
    for leaf, z in flatten_coeffs(root, set(sk["parts"])):
        groups.setdefault(leaf.attr, []).append((leaf, z))
    A = FQ12.one()
    for attr, items in groups.items():
        Dj, Dpj = sk["parts"][attr]
        if len(items) == 1:
            leaf, z = items[0]
            A = A * ops.expt(_leaf_value(ops, sk, ct, leaf), z)
            continue
        c1, c2 = None, None
        for leaf, z in items:
            Cy, Cpy = ct["leaf"][id(leaf)]
            t1, t2 = ops.exp1(Cy, z), ops.exp2(Cpy, z)
            c1 = t1 if c1 is None else add(c1, t1)
            c2 = t2 if c2 is None else add(c2, t2)
        A = A * ops.pair(Dj, c1) * ops.pair(c2, Dpj).inv()
    return _finish(ops, sk, ct, A)


STRATEGIES = {"naive": decrypt_naive, "flatten": decrypt_flatten, "merge": decrypt_merge}
COUNTERS = {"naive": count_naive, "flatten": count_flatten, "merge": count_merge}


def random_message(rng):
    return pairing(G2, G1) ** rng.randrange(1, R)


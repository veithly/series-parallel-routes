import itertools
import unittest

from series_parallel_routes import Network


def shapes(labels):
    if len(labels) == 1:
        yield labels
    else:
        for i in range(1, len(labels)):
            for a in shapes(labels[:i]):
                for b in shapes(labels[i:]):
                    for op in ("P", "S"):
                        yield a + b + (op,)


def all_paths(expr):
    """Independent expansion of every possible directed path, ignoring capacity."""
    stack = []
    for token in expr:
        if token in ("P", "S"):
            b, a = stack.pop(), stack.pop()
            stack.append(a | b if token == "P" else {l + r for l in a for r in b})
        else:
            stack.append({(token,)})
    return stack.pop()


class TestNetwork(unittest.TestCase):
    def test_exhaustive(self):
        cases = 0
        for n in range(1, 5):
            labels = tuple("abcd"[:n])
            for expr in shapes(labels):
                paths = all_paths(expr)
                cuts = [set(c) for k in range(n+1)
                        for c in itertools.combinations(labels, k)
                        if all(set(c).intersection(p) for p in paths)]
                for caps in itertools.product(range(3), repeat=n):
                    cases += 1
                    cc = dict(zip(labels, caps))
                    net = Network((t, cc[t]) if t in cc else t for t in expr)
                    optimum = min(sum(cc[e] for e in c) for c in cuts)
                    self.assertEqual(net.value, optimum)
                    self.assertIn(set(net.cut()), cuts)
                    self.assertEqual(sum(cc[e] for e in net.cut()), optimum)
                    used = set()
                    for i in range(net.value):
                        route = net.route(i)
                        self.assertIn(tuple(e for e, _ in route), paths)
                        for e, slot in route:
                            self.assertTrue(0 <= slot < cc[e])
                            self.assertNotIn((e, slot), used)
                            used.add((e, slot))
        self.assertEqual(cases, 3477)

    def test_deep_and_large(self):
        cap = 10**1000
        tokens = [("0", cap)]
        for i in range(1, 4000):
            tokens.extend([(str(i), cap), "S"])
        net = Network(tokens)
        self.assertEqual(net.value, cap)
        self.assertEqual(net.cut(), ("0",))
        self.assertEqual(net.route(cap-1), tuple((str(i), cap-1) for i in range(4000)))

    def test_malformed(self):
        for seq in [[], ["P"], [("x", 1), "S"], [("x", 2), ("y", 3)],
                    [("x", 1), ("x", 1), "P"], [("", 2)], [("x", True)],
                    [("x", -1)], [("x", 1.2)], [("x",)], ["Q"], [(1, 2)]]:
            with self.assertRaises(ValueError):
                Network(seq)

    def test_bad_index(self):
        net = Network([("x", 1)])
        for i in (-1, 1):
            with self.assertRaises(IndexError):
                net.route(i)
        with self.assertRaises(TypeError):
            net.route(False)
        with self.assertRaises(IndexError):
            Network([("zero", 0)]).route(0)


if __name__ == "__main__":
    unittest.main()

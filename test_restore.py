import unittest
import numpy as np
from restore import charts, restore, reduce, psnr, tile_ssim, METHODS, sweep


class RestoreChecks(unittest.TestCase):
    def test_constant(self):
        for method in METHODS:
            a = restore(np.full((8, 10), 80.), 2, method)
            self.assertEqual(a.shape, (16, 20))
            np.testing.assert_allclose(a, 80., atol=.001)

    def test_psnr(self):
        a = np.zeros((8, 8))
        self.assertTrue(np.isinf(psnr(a, a)))
        self.assertAlmostEqual(psnr(a, a+25.5), 20.)

    def test_tile_ssim(self):
        x, y = charts()["texture"], charts()["rings"]
        self.assertAlmostEqual(tile_ssim(x, x), 1)
        self.assertAlmostEqual(tile_ssim(x, y), tile_ssim(y, x))
        self.assertLess(tile_ssim(x, y), 1)

    def test_backprojection(self):
        low = reduce(charts()["edge"], 2)
        def err(i):
            high = restore(low, 2, "backprojection", i)
            return np.abs(reduce(high, 2)-low).mean()
        self.assertLess(err(4), err(0))

    def test_scale(self):
        with self.assertRaises(ValueError):
            reduce(np.ones((9, 9)), 2)

    def test_pairing(self):
        groups = {}
        for *key, method, db, sim, err in sweep():
            groups.setdefault(tuple(key), set()).add(method)
            self.assertTrue(np.isfinite([db, sim, err]).all())
        self.assertEqual(len(groups), 66)
        self.assertTrue(all(v == set(METHODS) for v in groups.values()))


"""Contract checks runnable with unittest or pytest."""

import unittest

from jambo_ml.simulate.world.business import business


class TestBusiness(unittest.TestCase):
    def test_replay_and_order(self) -> None:
        first = [business(7, i) for i in range(10)]
        self.assertEqual(first[::-1], [business(7, i) for i in reversed(range(10))])
        self.assertNotEqual(first, [business(8, i) for i in range(10)])

    def test_negative_index(self) -> None:
        with self.assertRaises(ValueError):
            business(42, -1)

    def test_contract(self) -> None:
        stores = [business(42, i) for i in range(256)]
        self.assertEqual(len({s.store_id for s in stores}), len(stores))
        self.assertEqual({s.currency for s in stores}, {"USD", "CAD"})
        self.assertEqual({s.segment for s in stores}, {"apparel", "footwear"})
        self.assertTrue(any(s.weekend_weight == 1 for s in stores))
        self.assertTrue(any(s.weekend_weight < 1 for s in stores))
        self.assertTrue(any(s.weekend_weight > 1 for s in stores))
        self.assertTrue(any(s.weekly_visits < 150 for s in stores))
        self.assertTrue(any(s.weekly_visits >= 600 for s in stores))
        for s in stores:
            self.assertTrue(8 <= s.open_hour <= 11)
            self.assertTrue(17 <= s.close_hour <= 21)
            self.assertTrue(30 <= s.weekly_visits <= 2400)
            self.assertEqual(len(s.size_weights), 7 if s.segment == "footwear" else 5)
            self.assertAlmostEqual(sum(s.size_weights), 1)
            self.assertTrue(all(w > 0 for w in s.size_weights))

    def test_volume_floor_preserves_profile_and_sparse_control(self) -> None:
        from dataclasses import replace

        from jambo_ml.simulate.world.shopper import preferences

        for seed in (7, 42):
            changed = 0
            for index in range(128):
                original = business(seed, index, traffic_floor=False)
                current = business(seed, index)
                self.assertEqual(replace(current, weekly_visits=original.weekly_visits), original)
                conversion = preferences(seed, original).conversion
                self.assertGreaterEqual(current.weekly_visits * conversion, 30)
                if current != original:
                    changed += 1
                    self.assertGreater(current.weekly_visits, original.weekly_visits)
                    self.assertLess(current.weekly_visits * conversion, 41)
            self.assertTrue(0 < changed < 128)
        self.assertEqual(business(42, 14, traffic_floor=False).weekly_visits, 59)

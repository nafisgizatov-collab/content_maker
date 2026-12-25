"""Synthetic fixtures only. Run with unittest discover in this directory."""
import unittest

from compare import compare


class SeriesComparison(unittest.TestCase):
    def test_self_excluded_missing_and_zero(self):
        rows = [
            dict(media_id="a", media_views=900, media_follows=3, media_reach=200),
            dict(media_id="b", media_views=100, media_follows=0, media_reach=10),
            dict(media_id="c", media_views=200, media_follows=2, media_reach=0),
            dict(media_id="d", media_reach=20),
        ]
        data = compare(rows)
        self.assertEqual(data["a"]["views_multiple"], 6)
        self.assertEqual(data["a"]["views"]["n"], 2)
        self.assertEqual(data["a"]["follows_per_1000"]["value"], 15)
        self.assertEqual(data["b"]["follows_per_1000"]["value"], 0)
        self.assertIsNone(data["c"]["follows_per_1000"]["value"])
        self.assertIsNone(data["d"]["follows_per_1000"]["value"])
        self.assertIsNone(data["d"]["views_multiple"])

    def test_no_baseline(self):
        row = dict(media_id="a", media_views=1)
        self.assertIsNone(compare([row])["a"]["views_multiple"])
        rows = [row, dict(media_id="b", media_views=0)]
        self.assertIsNone(compare(rows)["a"]["views_multiple"])
        self.assertEqual(compare(rows)["b"]["views_multiple"], 0)

    def test_existing_rules(self):
        base = dict(format_kind="girl_episode", project_caption=True,
                    duration_s=20, media_reel_avg_watch_time=21000)
        data = compare([dict(base, media_id="a", media_reel_skip_rate=.5),
                        dict(base, media_id="b", media_reel_skip_rate=.51),
                        dict(base, media_id="c")])
        self.assertEqual(data["a"]["watch_pct"]["value"], 105)
        self.assertFalse(data["a"]["recommend_rework_and_unpublish"])
        self.assertTrue(data["b"]["recommend_rework_and_unpublish"])
        self.assertIsNone(data["c"]["recommend_rework_and_unpublish"])
        with self.assertRaises(ValueError):
            compare([dict(media_id="a"), dict(media_id="a")])


if __name__ == "__main__":
    unittest.main()

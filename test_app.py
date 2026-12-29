import os
import unittest
from datetime import datetime, timezone

os.environ.pop("GITHUB_GATEWAY_BASE_URL", None)
import app


class SweaterOpsTest(unittest.TestCase):
    def test_demo_mode_without_gateway(self):
        repos, mode = app.fetch_repos()
        self.assertEqual(mode, "demo")
        self.assertTrue(repos)

    def test_ranking_prefers_open_and_stale(self):
        now = datetime(2026, 12, 28, tzinfo=timezone.utc)
        busy = {"name": "a", "open_issues_count": 5, "pushed_at": "2026-12-01T00:00:00Z"}
        quiet = {"name": "b", "open_issues_count": 0, "pushed_at": "2026-12-28T00:00:00Z"}
        self.assertGreater(app.score(busy, now), app.score(quiet, now))

    def test_brief_lists_top_five(self):
        brief, ranked = app.make_brief(app.DEMO_REPOS, "demo")
        self.assertIn("daily brief", brief)
        self.assertLessEqual(len(ranked), len(app.DEMO_REPOS))

    def test_no_token_expected(self):
        for key in ("GITHUB_TOKEN", "GH_TOKEN", "GITHUB_PAT"):
            os.environ.pop(key, None)
        self.assertFalse(app.token_present())


if __name__ == "__main__":
    unittest.main()

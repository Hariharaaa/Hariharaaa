"""python3 -m unittest discover -s scripts"""
import copy
import datetime as dt
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

import update_activity as ua

NOW = dt.datetime(2026, 12, 23, 14, 5, tzinfo=dt.timezone.utc)


def commit(message, date, login=ua.LOGIN, parents=1):
    return {"messageHeadline": message, "committedDate": date, "url": f"https://github.com/{ua.LOGIN}/x/commit/1", "parents": {"totalCount": parents}, "author": {"user": login and {"login": login}}}


def repo(name, commits=(), private=False, stars=0, langs=(("Python", 60), ("Rust", 40))):
    return {"name": name, "isPrivate": private, "pushedAt": "2026-12-20T10:00:00Z", "stargazerCount": stars, "releases": {"nodes": []},
            "languages": {"edges": [{"size": b, "node": {"name": a}} for a, b in langs]},
            "defaultBranchRef": {"target": {"history": {"nodes": list(commits)}}}}


def answer(repos):
    start = dt.date(2025, 12, 21)
    days = [{"date": str(start + dt.timedelta(i)), "contributionCount": 3 if i % 9 == 0 else 0} for i in range(ua.WEEKS * 7)]
    weeks = [{"contributionDays": days[i:i + 7]} for i in range(0, len(days), 7)]
    return {"contributionsCollection": {"contributionCalendar": {"totalContributions": 63, "weeks": weeks}},
            "repositories": {"totalCount": len(repos), "nodes": repos}}


GOOD = answer([repo(ua.LOGIN, [commit("Refresh activity", "2026-12-23T09:00:00Z")], langs=()),
               repo("Kavrix", [commit("Merge main", "2026-12-22T09:00:00Z", parents=2), commit("Bump deps", "2026-12-21T12:00:00Z", "dependabot[bot]"),
                               commit("Update README.md", "2026-12-21T09:00:00Z"), commit('Add "scan" <mode> 🚁', "2026-12-20T09:00:00Z")], stars=2)])


class Activity(unittest.TestCase):
    def test_picks_the_latest_real_commit(self):
        out = ua.summarize(GOOD, NOW)
        self.assertEqual((out["commits"][0]["repo"], out["commits"][0]["message"]), ("Kavrix", 'Add "scan" <mode> 🚁'))
        self.assertNotIn(ua.LOGIN, [r["repo"] for r in out["recent"]])

    def test_private_repositories_never_get_in(self):
        out = ua.summarize(answer([repo("Open"), repo("Secret", [commit("Hidden work", "2026-12-22T09:00:00Z")], private=True, stars=9)]), NOW)
        self.assertNotIn("Secret", json.dumps(out))
        self.assertEqual(out["stars"], 0)

    def test_saves_only_when_something_changed(self):
        old = ua.summarize(GOOD, NOW)
        later = ua.summarize(GOOD, NOW + dt.timedelta(hours=ua.RESTAMP_HOURS - 1))
        later["days"].append(["2026-12-27", 0])
        self.assertFalse(ua.worth_saving(later, old))
        self.assertTrue(ua.worth_saving(ua.summarize(GOOD, NOW + dt.timedelta(hours=ua.RESTAMP_HOURS)), old))
        busier = copy.deepcopy(later)
        busier["days"][-1][1] = 1
        self.assertTrue(ua.worth_saving(busier, old))

    def test_failure_keeps_the_last_good_panel(self):
        broken = answer([repo("Kavrix")])
        broken["contributionsCollection"]["contributionCalendar"]["weeks"] = []
        for reply in ({"side_effect": OSError("offline")}, {"return_value": broken}):
            with TemporaryDirectory() as d, mock.patch.multiple(ua, DATA=Path(d) / "a.json", OUT=Path(d) / "out", README=Path(d) / "r.md"), \
                    mock.patch.dict("os.environ", GITHUB_TOKEN="x"), mock.patch("sys.argv", ["x"]), mock.patch.object(ua, "fetch", **reply):
                ua.DATA.write_text("{}")
                with self.assertRaises((OSError, ValueError)):
                    ua.main()
                self.assertEqual(ua.DATA.read_text(), "{}")
                self.assertFalse(ua.OUT.exists() or ua.README.exists())

    def test_draws_awkward_text_and_empty_data(self):
        import xml.dom.minidom as xml
        from draw_activity import PANELS
        odd = ua.summarize(GOOD, NOW)
        quiet = dict(odd, commits=[], recent=[], days=[[d, 0] for d, _ in odd["days"]], releases=[dict(repo="Kavrix", tag="v1.0", date="2026-12-01", url="https://github.com/Hariharaaa/Kavrix")])
        for data in (odd, quiet):
            for panel in PANELS.values():
                xml.parseString(panel(data))


if __name__ == "__main__":
    unittest.main()

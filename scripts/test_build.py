"""python3 -m unittest discover -s scripts"""
import unittest

from build_readme import activity, link, picture
from build_site import to_html


class Build(unittest.TestCase):
    def test_commit_text_cannot_break_out(self):
        self.assertEqual(link("https://github.com/Hariharaaa/x", "<!-- activity:end --><b>"),
                         '<a href="https://github.com/Hariharaaa/x">&lt;!-- activity:end --&gt;&lt;b&gt;</a>')
        for url in ("https://example.com/", "https://github.com/HariharaaaX/x", "javascript:alert(1)"):
            with self.assertRaises(ValueError):
                link(url, "x")

    def test_empty_lists_are_left_out(self):
        data = {"refreshed": "2026-12-29T04:01Z", "total": 0, "repos": 0, "stars": 0, "languages": [], "days": [], "commits": [], "recent": [], "releases": []}
        for heading in ("Latest public commit", "Recently active", "Latest releases"):
            self.assertNotIn(heading, activity(data))
        data["releases"] = [{"tag": "v1", "repo": "x", "url": "https://github.com/Hariharaaa/x/releases/v1", "date": "2026-12-01"}]
        self.assertIn("Latest releases", activity(data))

    def test_still_picture_for_reduced_motion(self):
        """The animated files are offered only to visitors who haven't asked for less motion, desktop first."""
        import re
        rows = re.findall(r'media="([^"]+)" srcset="([^"]+)"', picture("hero/hero", "x", moves=True))
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(("no-preference" in media) == ("-motion" in file) for media, file in rows))
        self.assertEqual([file for media, file in rows if "no-preference" not in media][0], "assets/hero/hero-dark.webp")
        self.assertTrue(all("min-width" in rows[i][0] for i in (0, 1, 4, 5)))

    def test_world_has_every_place(self):
        """Every featured project has a camera, a landmark and a link on the site, and the model has the points they sit on."""
        import json
        import re
        from build_readme import PROJECTS, ROOT
        code, page, model = (ROOT / "site/world.js").read_text(), (ROOT / "site/index.html").read_text(), (ROOT / "assets/models/world.glb").read_bytes()
        views, marks = code.split("const VIEWS")[1].split("\n}")[0], code.split("const marks")[1].split("\n")[0]
        for p in PROJECTS["featured"]:
            self.assertIn(f"  {p['id']}: {{", views)
            self.assertIn(f"{p['id']}: [", marks)
            self.assertIn(f'href="#{p["id"]}" data-place="{p["id"]}"', page)
        exports = set(re.findall(r"\bas (\w+)[,}]", (ROOT / "site/three.js").read_text()[-3000:]))
        self.assertLessEqual(set(re.findall(r"\bT\.([A-Z]\w+)", code)), exports)
        about = json.loads(model[20:20 + int.from_bytes(model[12:16], "little")])["scenes"][0]["extras"]
        self.assertLessEqual(set(re.findall(r"place: '(\w+)'", views) + re.findall(r"places\.(\w+)", code)), set(about["places"]))

    def test_case_study_markup(self):
        self.assertEqual(to_html("**Bold** & <i>\n\nList:\n- one\n- two"),
                         "<p><strong>Bold</strong> &amp; &lt;i&gt;</p><p>List:</p><ul><li>one</li><li>two</li></ul>")


if __name__ == "__main__":
    unittest.main()

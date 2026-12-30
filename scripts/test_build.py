"""python3 -m unittest discover -s scripts"""
import json
import math
import re
import unittest

import draw_stack
from build_readme import PROJECTS, ROOT, activity, buttons, fill, keys, link, row
from build_site import to_html


class Build(unittest.TestCase):
    def test_commit_text_cannot_break_out(self):
        self.assertEqual(link("https://github.com/Hariharaaa/x", "<!-- activity:end --><b>"),
                         '<a href="https://github.com/Hariharaaa/x">&lt;!-- activity:end --&gt;&lt;b&gt;</a>')
        for url in ("https://example.com/", "https://github.com/HariharaaaX/x", "javascript:alert(1)"):
            with self.assertRaises(ValueError):
                link(url, "x")

    def test_empty_lists_are_left_out(self):
        data = {"refreshed": "2026-12-29T04:01Z", "total": 0, "active": 0, "repos": 0, "stars": 0, "languages": [], "days": [], "commits": [], "recent": [], "releases": []}
        for heading in ("Latest public commit", "Recently active", "Latest releases"):
            self.assertNotIn(heading, activity(data))
        data["releases"] = [{"tag": "v1", "repo": "x", "url": "https://github.com/Hariharaaa/x/releases/v1", "date": "2026-12-01"}]
        self.assertIn("Latest releases", activity(data))

    def test_replaced_projects_stay_replaced(self):
        """Finotch, Valtrix and DisasterReliefRail took these places, and there is no open source section any more."""
        places = [ROOT / "README.md", *ROOT.glob("data/*.json"), *ROOT.glob("data/walkthroughs/*.md"), *ROOT.glob("site/*.html"), ROOT / "site/script.js"]
        text = " ".join(p.read_text().lower() for p in places)
        for gone in ("prompt security gateway", "authentiq", "crowdfund", "open source", "open-source"):
            self.assertNotIn(gone, text)
        names = [m["name"] for m in PROJECTS["missions"]]
        self.assertEqual(len(names), len(set(names)))
        for name in ("Finotch", "Valtrix", "DisasterReliefRail"):
            self.assertIn(name, names)

    def test_every_button_is_drawn_and_linked(self):
        drawn = {file for file, *_ in keys()}
        for m in PROJECTS["missions"]:
            for file, _, word, _, url in row(m):
                self.assertIn(file, drawn)
                self.assertIn(f'href="{url}"', buttons(row(m)))
        for file in drawn:
            for end in ("", "-mobile", "-light", "-mobile-light"):
                self.assertTrue((ROOT / f"assets/buttons/{file}{end}.svg").exists(), file + end)

    def test_own_words_survive(self):
        """Only what stands between the markers is replaced."""
        readme = (ROOT / "README.md").read_text().replace("<!-- diagnostics:start -->", "My own paragraph.\n\n<!-- diagnostics:start -->")
        self.assertIn("My own paragraph.", fill(readme))

    def test_both_themes_and_phones(self):
        """Every picture on the page has a version for each theme, and everything as wide as the page has one for phones."""
        for picture in re.findall(r"<picture>.*?</picture>", (ROOT / "README.md").read_text()):
            files = re.findall(r'(?:srcset|src)="([^"]+)\.svg"', picture)
            self.assertIn(f"{files[-1]}-light", files)
            if 'width="' in picture:
                self.assertEqual(files, [f"{files[-1]}{end}" for end in ("-mobile-light", "-mobile", "-light", "")])

    def test_archive_has_every_project_once(self):
        archive = fill((ROOT / "README.md").read_text()).split("<!-- archive:start -->")[1].split("<!-- archive:end -->")[0]
        for name in {p["name"] for p in PROJECTS["missions"] + PROJECTS["more"]}:
            self.assertEqual(archive.count(f"<summary><b>{name}</b>"), 1, name)

    def test_core_has_every_part(self):
        """Every featured project has a camera, a landmark, words and a link on the site, and the model has the parts they belong to."""
        code, page, words, model = (ROOT / "site/core.js").read_text(), (ROOT / "site/index.html").read_text(), (ROOT / "site/script.js").read_text(), (ROOT / "assets/models/core.glb").read_bytes()
        views, marks, parts = code.split("const VIEWS")[1].split("\n}")[0], code.split("const marks")[1].split("\n")[0], words.split("const PARTS")[1].split("\n}")[0]
        for p in PROJECTS["featured"]:
            self.assertIn(f"  {p['id']}: {{", views)
            self.assertIn(f"{p['id']}: [", marks)
            self.assertIn(f"  {p['id']}: [", parts)
            self.assertIn(f'href="#{p["id"]}" data-place="{p["id"]}"', page)
        exports = set(re.findall(r"\bas (\w+)[,}]", (ROOT / "site/three.js").read_text()[-3000:]))
        self.assertLessEqual(set(re.findall(r"\bT\.([A-Z]\w+)", code)), exports)
        head = json.loads(model[20:20 + int.from_bytes(model[12:16], "little")])
        names = {n["name"] for n in head["nodes"]}
        self.assertLessEqual(set(re.findall(r"layer: '([\w ]+)'", views)) | set(re.findall(r"\bby\.(\w+)", code)), names)
        self.assertEqual(int.from_bytes(model[8:12], "little"), len(model))

    def test_stack_labels_use_the_films_camera(self):
        """The label lines are worked out from the scene's own numbers, or they point past the layers."""
        scene = (ROOT / "blender/workshop/places.py").read_text()
        yaw, pitch, far, look, lens = map(float, re.search(r"STACK = dict\(yaw=(\S+), pitch=(\S+), far=(\S+), look=\(0, 0, (\S+)\), lens=(\S+)\)", scene).groups())
        for name, a, b in (("yaw", yaw, math.degrees(draw_stack.YAW)), ("pitch", pitch, math.degrees(draw_stack.PITCH)), ("far", far, draw_stack.FAR), ("look", look, draw_stack.LOOK), ("lens", lens, draw_stack.LENS),
                           ("gap", float(re.search(r"^GAP, CLOSED = (\S+),", scene, re.M)[1]), draw_stack.GAP)):
            self.assertAlmostEqual(a, b, msg=name)

    def test_case_study_markup(self):
        self.assertEqual(to_html("**Bold** & <i>\n\nList:\n- one\n- two"),
                         "<p><strong>Bold</strong> &amp; &lt;i&gt;</p><p>List:</p><ul><li>one</li><li>two</li></ul>")


if __name__ == "__main__":
    unittest.main()

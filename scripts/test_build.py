"""python3 -m unittest discover -s scripts"""
import unittest

from build_readme import link
from build_site import to_html


class Build(unittest.TestCase):
    def test_commit_text_cannot_break_out(self):
        self.assertEqual(link("https://github.com/Hariharaaa/x", "<!-- activity:end --><b>"),
                         '<a href="https://github.com/Hariharaaa/x">&lt;!-- activity:end --&gt;&lt;b&gt;</a>')
        for url in ("https://example.com/", "https://github.com/HariharaaaX/x", "javascript:alert(1)"):
            with self.assertRaises(ValueError):
                link(url, "x")

    def test_case_study_markup(self):
        self.assertEqual(to_html("**Bold** & <i>\n\nList:\n- one\n- two"),
                         "<p><strong>Bold</strong> &amp; &lt;i&gt;</p><p>List:</p><ul><li>one</li><li>two</li></ul>")


if __name__ == "__main__":
    unittest.main()

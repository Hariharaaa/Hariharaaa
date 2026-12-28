# Looking after this profile

Projects and achievements live in `data/`. The README, the drawings and the companion site are all built from there.

| To change | Edit | Then run |
| --- | --- | --- |
| A project, its links or its diagram | [`data/projects.json`](../data/projects.json) | `python3 scripts/build_readme.py` |
| A featured project's name, colour or poster line (`bounty`, and only something true) | [`data/projects.json`](../data/projects.json) | `python3 scripts/build_assets.py` and `python3 scripts/build_readme.py` |
| A walkthrough | `data/walkthroughs/` | `python3 scripts/build_readme.py` |
| An event on the timeline | [`data/achievements.json`](../data/achievements.json) | `python3 scripts/build_assets.py` and `python3 scripts/build_readme.py` |
| The hero, covers, buttons or stack | `scripts/draw_*.py` | `python3 scripts/build_assets.py` |
| Overview, experience, contact | `README.md` | nothing |

In `README.md`, only the text between `<!-- projects:start -->` and `<!-- projects:end -->` (and the same for `more` and `achievements`) is generated. The rest is never overwritten.

Before you push, run `python3 scripts/validate.py`. Add `--links` to open every outside link too. No packages to install: it's all standard Python 3.9 or later.

## Add a hackathon project

1. Copy an entry in the `more` list of `data/projects.json` and change it. `group` is the heading it goes under in the README, and `category` and `stack` are the filters on the site.
2. If it belongs on the timeline, add it to `data/achievements.json`. `status` has to be one of `Participant`, `Project submitted`, `Milestone completed`, `Finalist`, `Winner` or `Award recipient`, and only what you can prove.
3. Run `python3 scripts/build_assets.py`, `python3 scripts/build_readme.py` and `python3 scripts/validate.py`.

A featured project also needs a cover: a function in `scripts/draw_projects.py`, listed in `COVERS`. `scripts/draw_sea.py` hangs it on a wanted poster.

## The pirate theme

The ship, the sea, the rope, the posters and the paper are in `scripts/draw_sea.py`, and the map is in `scripts/draw_timeline.py`. It is inspired by One Piece, but every drawing is original. Keep it that way: no official logos, characters or stills.

The poster lettering is DejaVu Serif Bold, stored as outlines under `slab` in `scripts/glyphs.json`. Bitstream Vera is Copyright (c) 2003 Bitstream, Inc., DejaVu changes are in the public domain, and the [licence](https://dejavu-fonts.github.io/License.html) allows this use.

## The activity panel

[`update-profile.yml`](../.github/workflows/update-profile.yml) runs every six hours, and whenever you press **Run workflow** in the Actions tab. It reads public data from GitHub's API with the token GitHub gives every workflow, so there is no secret to set up.

- It commits only `data/activity.json` and `assets/generated/`, and only when something visible changed.
- With nothing new, it renews the "Last refreshed" date once a week.
- Bots, merges, dependency bumps and README updates never count as the latest commit. Private repositories are never read.
- If GitHub can't be reached, the run fails before it writes, and the last good panel stays up with its date.
- GitHub pauses schedules after 60 days without activity in a repository. If that happens, enable the workflow again in the Actions tab.

To run it on your own computer:

```bash
GITHUB_TOKEN=$(gh auth token) python3 scripts/update_activity.py
```

If Python on your Mac reports a certificate error, put `SSL_CERT_FILE=/etc/ssl/cert.pem` in front.

`snake.yml` is older and still draws the contribution snake to the `output` branch. The README no longer shows it, so you can delete that workflow whenever you like.

## The companion site

It's plain HTML, CSS and JavaScript in `site/`. To preview it:

```bash
python3 scripts/build_site.py && python3 -m http.server 4173 -d _site
```

To publish it the first time:

1. In the repository, open **Settings → Pages** and set **Source** to **GitHub Actions**.
2. In the **Actions** tab, open **Deploy companion site** and press **Run workflow**.
3. Open `https://hariharaaa.github.io/Hariharaaa/` and check that it works.
4. Then link to it from the README, and uncomment the triggers at the top of [`deploy-site.yml`](../.github/workflows/deploy-site.yml) so it redeploys by itself.

# Looking after this profile

Projects and achievements live in `data/`. The README, the drawings and the companion site are all built from there.

| To change | Edit | Then run |
| --- | --- | --- |
| A project, its links or its diagram | [`data/projects.json`](../data/projects.json) | `python3 scripts/build_readme.py` |
| A case study | `data/walkthroughs/` | `python3 scripts/build_readme.py` |
| The principles table | [`data/principles.json`](../data/principles.json) | `python3 scripts/build_assets.py` and `python3 scripts/build_readme.py` |
| An event on the timeline | [`data/achievements.json`](../data/achievements.json) | `python3 scripts/build_assets.py` and `python3 scripts/build_readme.py` |
| The toolkit | `STACK` in [`scripts/draw_brand.py`](../scripts/draw_brand.py) | `python3 scripts/build_assets.py` and `python3 scripts/build_readme.py` |
| The hero, a project's artwork or the colours | `scripts/draw_*.py` | `python3 scripts/build_assets.py` |
| Introduction, contact | `README.md` | nothing |
| Experience | `README.md` and [`site/index.html`](../site/index.html) | nothing |
| The site's look or its working models | `site/` | `python3 scripts/build_site.py` |

In `README.md`, only the text between markers like `<!-- projects:start -->` and `<!-- projects:end -->` is generated (projects, more, principles, achievements, toolkit and activity). The rest is never overwritten.

## The design

- One accent colour, with one meaning: the exact point where a rule you can check makes the call. `THEMES` in `scripts/draw_brand.py` and the top of `site/styles.css` hold the same colours for dark and light.
- Lettering in the drawings is stored as outlines in `scripts/glyphs.json`, because GitHub doesn't load fonts inside images. A missing character stops the build with a `KeyError`. The site uses Inter Tight, whose licence is in `site/fonts/OFL.txt`.
- Drawings move with CSS only. Each one is complete without its animation, and holds still when a visitor asks for reduced motion.

Before you push, run `python3 scripts/validate.py`. Add `--links` to open every outside link too. No packages to install: it's all standard Python 3.9 or later.

## Add a hackathon project

1. Copy an entry in the `more` list of `data/projects.json` and change it. `group` is the heading it goes under in the README, and `category` and `stack` are the filters on the site.
2. If it belongs on the timeline, add it to `data/achievements.json`. `status` has to be one of `Participant`, `Project submitted`, `Milestone completed`, `Finalist`, `Winner` or `Award recipient`, and only what you can prove.
3. Run `python3 scripts/build_assets.py`, `python3 scripts/build_readme.py` and `python3 scripts/validate.py`.

A featured project also needs artwork (a function in `scripts/draw_projects.py`, listed in `WIDE` or `SIDE`), a case study in `data/walkthroughs/` and a working model in `labs` in `site/script.js`.

## The activity panel

[`update-profile.yml`](../.github/workflows/update-profile.yml) runs every hour, and whenever you press **Run workflow** in the Actions tab. GitHub can start scheduled runs late when it's busy. It reads public data from GitHub's API with the token GitHub gives every workflow, so there is no secret to set up.

- It commits only `data/activity.json`, `assets/generated/` and the activity section of `README.md`, and only when something visible changed. A commit then republishes the site.
- With nothing new, it renews the sync time once a day instead of every hour, so the history doesn't fill with empty commits. `RESTAMP_HOURS` in `scripts/update_activity.py` sets this.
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

[`deploy-site.yml`](../.github/workflows/deploy-site.yml) publishes it to `https://hariharaaa.github.io/Hariharaaa/` when `site/` or `data/` changes, and after each activity commit. **Settings → Pages → Source** has to stay on **GitHub Actions**.

While someone has the site open, it asks GitHub for new public events every five minutes. GitHub allows 60 such requests an hour per visitor. Past that, or if GitHub is down, the site says so and shows the last saved copy.

## Checks

[`validate-profile.yml`](../.github/workflows/validate-profile.yml) runs the tests on every push. On Mondays, or when you run it by hand, it also opens every outside link and fails if one is broken.

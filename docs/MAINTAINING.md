# Looking after this profile

Projects, the resume and achievements live in `data/`. The README, its drawings and the companion site are all built from there.

| To change | Edit | Then run |
| --- | --- | --- |
| A project's card, buttons, result or team | `missions` in [`data/projects.json`](../data/projects.json) | `python3 scripts/build_assets.py` and `python3 scripts/build_readme.py` |
| A project in the longer list | `more` in [`data/projects.json`](../data/projects.json) | `python3 scripts/build_readme.py` |
| An event in the full record | [`data/achievements.json`](../data/achievements.json) | `python3 scripts/build_readme.py` |
| The mission dossier | [`data/resume.json`](../data/resume.json) | `python3 scripts/build_assets.py` and `python3 scripts/build_readme.py` |
| The resume PDF | [`data/resume.html`](../data/resume.html) | see [The resume](#the-resume) |
| The name, the introduction, the questions in mission control, the last transmission | [`scripts/draw_missions.py`](../scripts/draw_missions.py) | `python3 scripts/build_assets.py` and `python3 scripts/build_readme.py` |
| The technologies in orbit | `STACK` in [`scripts/draw_stack.py`](../scripts/draw_stack.py) | `python3 scripts/build_assets.py` and `python3 scripts/build_readme.py` |
| Section titles, contact buttons, the links that prove an answer | top of [`scripts/build_readme.py`](../scripts/build_readme.py) | `python3 scripts/build_assets.py` and `python3 scripts/build_readme.py` |
| The films | `blender/` | see [The films](#the-films) |
| A case study or working model on the site | `data/walkthroughs/`, `featured` in `data/projects.json`, `site/` | `python3 scripts/build_site.py` |

In `README.md`, only the text between markers like `<!-- projects:start -->` and `<!-- projects:end -->` is generated. Anything you write outside them is never overwritten.

Before you push, run `python3 -m unittest discover -s scripts` and `python3 scripts/validate.py`. Add `--links` to the second one to open every outside link too. No packages to install: it's all standard Python 3.9 or later. Only the films need Blender.

## The design

- It is a journey. The hero starts in orbit over India, each section begins at the next world, and the page ends on the Moon, looking back. `STOPS` in [`scripts/draw_space.py`](../scripts/draw_space.py) is the route.
- One astronaut appears throughout: the hero, the identity file, mission control, the galaxy and the Moon. It is modelled in [`blender/astronaut.py`](../blender/astronaut.py), mission patch included.
- Cyan is information and navigation. Orange is a discovery, an award or something that matters, and nothing else is orange. The colours are at the top of `scripts/draw_space.py`.
- Each film tells what its project does. Don't add one that only decorates.
- The panels are dark in both of GitHub's themes, so there is one version of each, plus a tall one for phones. The tall one also goes to tablets, where GitHub's sidebar leaves the README a narrow column.
- Every panel is one SVG that carries everything: a still, its film as AVIF on top, and the words as sharp vector outlines. GitHub allows no scripts and no outside files in them. When a visitor asks for less motion the film is hidden and the still stays.
- Lettering is stored as outlines in `scripts/glyphs.json`, because GitHub doesn't load fonts inside images. A missing character stops the build with a `KeyError`.
- Everything a visitor downloads before opening a section has to stay under 5 MB. `scripts/validate.py` adds it up the way GitHub sends it, compressed.

## Add a project

1. Copy an entry in `missions` in `data/projects.json` and change it. `group` is the section, `shape` is `lead`, `wide` or `half`, and half cards come in twos. Only write what you can prove.
2. Give it a film: a function in [`blender/missions.py`](../blender/missions.py) with `@film(...)` above it, named like the `id`.
3. Render it, compose it, then run the two build scripts and `python3 scripts/validate.py`.

A smaller project needs none of that: copy an entry in `more` and run `python3 scripts/build_readme.py`. `category` and `stack` are the filters on the site. In `data/achievements.json`, `status` has to be one of `Participant`, `Project submitted`, `Milestone completed`, `Finalist`, `Winner` or `Award recipient`.

## The films

These are made on your own computer, never by GitHub Actions. You need [Blender](https://www.blender.org) (made with 5.3.1), ffmpeg with AV1, and a computer with a graphics card. The scenes are Python scripts, so there is no `.blend` file to look after. Frames go to `renders/`, which Git ignores, and the finished films to `art/`.

1. Draft two moments of a film, a few seconds a picture:

   ```bash
   blender -b --factory-startup --python blender/render_all.py -- vantage --draft .2 .6
   ```

2. Render it. It picks up where it stopped, so you can interrupt it. All of them together take a few hours on an Apple M5. Run one at a time, because two don't fit in the memory of most graphics cards.

   ```bash
   blender -b --factory-startup --python blender/render_all.py -- vantage
   ```

3. Add the glow, close the loop and save it in `art/`:

   ```bash
   python3 scripts/compose.py vantage-wide
   ```

4. Put it in its panel:

   ```bash
   python3 scripts/build_assets.py
   ```

`OPENS` in [`scripts/compose.py`](../scripts/compose.py) is the moment a loop starts on, which is also the still. `QUALITY` there trades size for detail.

| File | What it makes |
| --- | --- |
| `blender/hero.py` | The hero, wide and tall |
| `blender/missions.py` | One film for each project |
| `blender/places.py` | The portrait, the control room, the Moon and the small drifting astronaut |
| `blender/worlds.py` | The planet beside each section title |
| `blender/astronaut.py`, `station.py`, `earth.py`, `sky.py`, `props.py`, `half_planet.py`, `storm.py` | What they are made of |
| `blender/stage.py`, `materials.py`, `shapes.py`, `lighting.py` | The shared tools |
| `blender/textures/` | Screens, passes and the patch, drawn by `scripts/draw_textures.py` |
| `blender/world/` | The 3D world on the companion site, on its own |

To make the site's world again after a change (about half a minute):

```bash
blender -b --factory-startup --python blender/world/export_web.py
```

## The resume

The PDF on this page is a copy made for the public. It has no phone number, and `scripts/validate.py` fails if one turns up. Change `data/resume.html`, then print it with Chrome:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --no-pdf-header-footer --print-to-pdf="$PWD/assets/resume/Harihara-Srinivas-T-Resume.pdf" "file://$PWD/data/resume.html"
```

## The activity panel

[`update-profile.yml`](../.github/workflows/update-profile.yml) runs every hour, and whenever you press **Run workflow** in the Actions tab. GitHub can start scheduled runs late when it's busy. It reads public data from GitHub's API with the token GitHub gives every workflow, so there is no secret to set up.

- It commits only `data/activity.json`, `assets/generated/` and the activity section of `README.md` (the contribution galaxy), and only when something visible changed. A commit then republishes the site.
- With nothing new, it renews the sync time once a day instead of every hour, so the history doesn't fill with empty commits. `RESTAMP_HOURS` in `scripts/update_activity.py` sets this.
- Bots, merges, dependency bumps and README updates never count as the latest commit. Private repositories are never read.
- Lists with nothing in them, such as releases, are left out until there is something to show.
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

The films in its gallery are the ones in `art/`. The world in the hero is drawn by `site/world.js` with [Three.js](https://threejs.org). It loads after the page, and is about 2.2 MB on the way in: the GLB, the storm and the library. It needs WebGL 2. Until it starts, and if it can't, visitors see a still of the same world from the same angle, and the links under it work as plain links. It draws nothing while it's off screen, and lowers its resolution if a machine can't keep up. `VIEWS` at the top of the file says where the camera goes for each place.

`site/three.js` is Three.js 0.187.0, cut down to the parts `world.js` uses. Its MIT licence is in `site/three.LICENSE.txt`. To update it, write an `entry.js` that exports the same names (they are on the last line of `site/three.js`) and run:

```bash
npm install three rolldown && npx rolldown entry.js --format esm --minify --file site/three.js
```

[`deploy-site.yml`](../.github/workflows/deploy-site.yml) publishes it to `https://hariharaaa.github.io/Hariharaaa/` when the site, its data or its drawings change, and after each activity commit. **Settings → Pages → Source** has to stay on **GitHub Actions**.

While someone has the site open, it asks GitHub for new public events every five minutes. GitHub allows 60 such requests an hour per visitor. Past that, or if GitHub is down, the site says so and shows the last saved copy.

## Checks

[`validate-profile.yml`](../.github/workflows/validate-profile.yml) runs the tests on every push. On Mondays, or when you run it by hand, it also opens every outside link and fails if one is broken.

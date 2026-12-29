# Looking after this profile

Projects and achievements live in `data/`. The README, the drawings and the companion site are all built from there.

| To change | Edit | Then run |
| --- | --- | --- |
| A project, its links or its diagram | [`data/projects.json`](../data/projects.json) | `python3 scripts/build_readme.py` |
| A case study | `data/walkthroughs/` | `python3 scripts/build_readme.py` |
| The principles table | [`data/principles.json`](../data/principles.json) | `python3 scripts/build_assets.py` and `python3 scripts/build_readme.py` |
| An event on the timeline | [`data/achievements.json`](../data/achievements.json) | `python3 scripts/build_assets.py` and `python3 scripts/build_readme.py` |
| The toolkit | `STACK` in [`scripts/draw_brand.py`](../scripts/draw_brand.py) | `python3 scripts/build_assets.py` and `python3 scripts/build_readme.py` |
| The 3D artwork: hero, projects, award, closing picture | `blender/` | see [The renders](#the-renders) |
| The words on the 3D artwork | [`scripts/draw_posters.py`](../scripts/draw_posters.py) | `python3 scripts/compose.py` |
| The other drawings, or the colours | `scripts/draw_*.py` | `python3 scripts/build_assets.py` |
| Introduction, contact | `README.md` | nothing |
| Experience | `README.md` and [`site/index.html`](../site/index.html) | nothing |
| The site's look or its working models | `site/` | `python3 scripts/build_site.py` |

In `README.md`, only the text between markers like `<!-- projects:start -->` and `<!-- projects:end -->` is generated (hero, projects, more, principles, achievements, toolkit, activity and closing). The rest is never overwritten.

## The design

- Everything is one miniature world. [`blender/build_world.py`](../blender/build_world.py) puts it together from four levels: orbit, land, machine and network. Each poster is a camera inside that world, the closing picture is the same world from far away, and the site shows it live.
- One clock drives the light. Every lit point knows when the orange signal reaches it, from 0 at the bottom of the network to 1 in orbit. The film and the site read the same number.
- Each place stands for something real: the network for Vantage, the lander and its planet for Yonder, the coast and storm for LEVee, the square for Kavrix, the laptop for Finotch, the dome for Dusk. Don't add a landmark that stands for nothing.
- One accent colour, for the point where a rule you can check makes the call, and for the award. `THEMES` in `scripts/draw_brand.py`, the top of `site/styles.css` and `INK` in `site/canvas.js` hold the same colours for dark and light.
- Three projects get a poster each. Three more share one panel. Everything else goes in the longer list, so the page stays short.
- The 3D pictures are WebP files, already lit and lettered. The toolkit, principles, timeline and activity panels are SVG, so the hourly update can redraw them without Blender.
- Lettering is stored as outlines in `scripts/glyphs.json`, because GitHub doesn't load fonts inside images. A missing character stops the build with a `KeyError`. The site uses Inter Tight, whose licence is in `site/fonts/OFL.txt`.
- Each README picture has a wide and a tall version. The tall one shows below 1100 pixels, because GitHub keeps its sidebar on tablets and leaves the README a narrow column.
- The SVGs move with CSS only and hold still when a visitor asks for reduced motion. The hero is an animated WebP, and those visitors get the still one instead.
- Everything a visitor downloads before opening a section has to stay under 5 MB. `scripts/validate.py` adds it up for each theme and width.

Before you push, run `python3 scripts/validate.py`. Add `--links` to open every outside link too. No packages to install: it's all standard Python 3.9 or later. Only the renders need Blender.

## Add a hackathon project

1. Copy an entry in the `more` list of `data/projects.json` and change it. `group` is the heading it goes under in the README, and `category` and `stack` are the filters on the site.
2. If it belongs on the timeline, add it to `data/achievements.json`. `status` has to be one of `Participant`, `Project submitted`, `Milestone completed`, `Finalist`, `Winner` or `Award recipient`, and only what you can prove.
3. Run `python3 scripts/build_assets.py`, `python3 scripts/build_readme.py` and `python3 scripts/validate.py`.

A featured project also needs artwork (a scene in `blender/`, listed in `SCENES` in `blender/render_all.py`, and its words in `scripts/draw_posters.py`; `POSTERS` in `scripts/build_readme.py` lists the ones with a picture of their own), a case study in `data/walkthroughs/` and a working model in `labs` in `site/script.js`. The first three in `data/projects.json` get a full section on the site.

## The renders

These are made on your own computer, never by GitHub Actions. You need [Blender](https://www.blender.org) (made with 5.3.1), Google Chrome, and a computer with a graphics card. The scenes are Python scripts, so there is no `.blend` file to look after. Everything is saved in `renders/`, which Git ignores.

1. Draft it, a few seconds a picture:

   ```bash
   blender -b --factory-startup --python blender/render_all.py -- vantage --draft
   ```

2. Render it properly. Leave out the names to render everything, and add `--theme dark` or `--cut tall` for part of it. The hero also renders the 120 frames of its loop, four times over (dark, light, wide and tall), which takes about an hour on an Apple M5. `--still` skips them.

   ```bash
   blender -b --factory-startup --python blender/render_all.py -- vantage --still
   ```

3. Put it on its plate, set the type and save the WebP files:

   ```bash
   python3 scripts/compose.py vantage
   ```

Run one render at a time, because two don't fit in the memory of most graphics cards.

| File | What it makes |
| --- | --- |
| `blender/build_world.py` | The whole world, and the clock that moves it |
| `blender/terrain.py`, `ocean.py`, `architecture.py`, `intelligence_layer.py`, `financial_network.py`, `spacecraft.py`, `atmosphere.py` | Its parts |
| `blender/hero.py`, `closing.py` | The hero and its loop, and the world from far away |
| `blender/vantage.py`, `yonder.py`, `levee.py` | The three posters |
| `blender/kavrix.py`, `finotch.py`, `dusk.py` | The shared panel, and the site's three tabs |
| `blender/award.py` | The seal in Recognition |
| `blender/export_web.py` | `assets/models/` for the site: the world as a light GLB, and the storm as a sheet of slices |
| `blender/materials.py`, `shapes.py`, `lighting.py` | The metals and glass, the modelling tools, and the studio they all share |
| `blender/finish.py` | The darkroom `scripts/compose.py` runs: glow, type, corners, WebP |

`python3 scripts/compose.py` with no names redoes every picture from what is in `renders/`. To make the site's model again, after any change to the world (about half a minute):

```bash
blender -b --factory-startup --python blender/export_web.py
```

## The activity panel

[`update-profile.yml`](../.github/workflows/update-profile.yml) runs every hour, and whenever you press **Run workflow** in the Actions tab. GitHub can start scheduled runs late when it's busy. It reads public data from GitHub's API with the token GitHub gives every workflow, so there is no secret to set up.

- It commits only `data/activity.json`, `assets/generated/` and the activity section of `README.md`, and only when something visible changed. A commit then republishes the site.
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

The world in the hero is drawn by `site/world.js` with [Three.js](https://threejs.org). It loads after the page, and is about 2.2 MB on the way in: the GLB, the storm and the library. It needs WebGL 2. Until it starts, and if it can't, visitors see a still of the same world from the same angle, and the links under it work as plain links. It draws nothing while it's off screen, and lowers its resolution if a machine can't keep up. `VIEWS` at the top of the file says where the camera goes for each place.

`site/three.js` is Three.js 0.187.0, cut down to the parts `world.js` uses. Its MIT licence is in `site/three.LICENSE.txt`. To update it, write an `entry.js` that exports the same names (they are on the last line of `site/three.js`) and run:

```bash
npm install three rolldown && npx rolldown entry.js --format esm --minify --file site/three.js
```

[`deploy-site.yml`](../.github/workflows/deploy-site.yml) publishes it to `https://hariharaaa.github.io/Hariharaaa/` when the site, its data or its drawings change, and after each activity commit. **Settings → Pages → Source** has to stay on **GitHub Actions**.

While someone has the site open, it asks GitHub for new public events every five minutes. GitHub allows 60 such requests an hour per visitor. Past that, or if GitHub is down, the site says so and shows the last saved copy.

## Checks

[`validate-profile.yml`](../.github/workflows/validate-profile.yml) runs the tests on every push. On Mondays, or when you run it by hand, it also opens every outside link and fails if one is broken.

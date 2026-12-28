<!--
Project sections are filled in from data/ by scripts/build_readme.py, and only between the start and end markers.
Section links use #user-content-... because short ones like #projects don't scroll on the profile page.
Images: desktop sources come first, because GitHub drops the width condition when a visitor forces a theme.
More in docs/MAINTAINING.md
-->

<h1 align="center">Harihara Srinivas T</h1>
<p align="center">Full Stack Engineer · AI Systems · Founder</p>

<p align="center">
<a href="https://yonder-the-space.vercel.app"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/icons/yonder-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/icons/yonder-light.svg"><img src="assets/icons/yonder-dark.svg" width="136" alt="Play Yonder"></picture></a>
<a href="https://vantage-portfolio.netlify.app/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/icons/vantage-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/icons/vantage-light.svg"><img src="assets/icons/vantage-dark.svg" width="136" alt="Explore Vantage"></picture></a>
<a href="https://pre-portfolio-plum.vercel.app/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/icons/portfolio-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/icons/portfolio-light.svg"><img src="assets/icons/portfolio-dark.svg" width="136" alt="View Portfolio"></picture></a>
<a href="mailto:harihara0328@gmail.com"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/icons/contact-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/icons/contact-light.svg"><img src="assets/icons/contact-dark.svg" width="136" alt="Contact Me"></picture></a>
</p>

<p align="center">
  <a href="#user-content-overview">Overview</a> ·
  <a href="#user-content-projects">Projects</a> ·
  <a href="#user-content-achievements">Achievements</a> ·
  <a href="#user-content-experience">Experience</a> ·
  <a href="#user-content-activity">Activity</a> ·
  <a href="#user-content-contact">Contact</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/one-piece/voyage.svg#still">
    <img src="assets/one-piece/voyage.svg" width="100%" alt="Sea chart from East Blue through Egghead to Elbaph.">
  </picture>
  <br>
  <a href="https://tenor.com/view/one-piece-pirate-ship-gif-1918174397060914378"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/one-piece/east-blue.png">
    <img src="assets/one-piece/east-blue.gif" width="100%" alt="Setting sail on the open sea in One Piece">
  </picture></a>
  <br>
  <a href="https://tenor.com/view/egghead-one-piece-luffy-gear-5-gear-fifth-gif-1564334655161517390"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/one-piece/egghead.png">
    <img src="assets/one-piece/egghead.gif" width="49%" alt="Gear Five Luffy in the Egghead arc">
  </picture></a>
  <a href="https://tenor.com/view/one-piece-elbaph-elbaf-laugh-laughing-gif-2743943258691431063"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/one-piece/elbaph.png">
    <img src="assets/one-piece/elbaph.gif" width="49%" alt="Luffy grinning in his Elbaph helmet">
  </picture></a>
  <br>
  <sub>One Piece GIFs via Tenor · Still artwork via Toei Animation
    (<a href="https://www.toei-animation.com/the-one-piece-premiere-2027/">East Blue</a>,
    <a href="https://www.toei-animation.com/one-piece-egghead-will-be-back-april-5-6/">Egghead</a>,
    <a href="https://www.toei-animation.com/one-piece-elbaph/">Elbaph</a>)
  </sub>
</p>

<a name="overview"></a>
I build AI products for decisions that are expensive to get wrong: when to fund a disaster response before it hits, whether a pilot is fit to fly, what a portfolio really holds. **AI reads and explains. Code you can check makes the call.**

I'm a third-year computer science student in Chennai, India, and founder of WebReel Studio and Valter.ai. I work across agentic AI, fintech, climate, developer infrastructure and privacy, at hackathon pace: idea to product in days.

## Projects

<p align="center">
  <a href="https://tenor.com/view/zoro-zoro-one-piece-roronoa-zoro-swordsman-katana-gif-26801487"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/one-piece/crew/zoro.png">
    <img src="assets/one-piece/crew/zoro.gif" width="32%" alt="Zoro gripping his sword">
  </picture></a>
  <a href="https://tenor.com/view/usopp-one-piece-stampede-one-piece-stampede-movie-gif-5006269540717004997"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/one-piece/crew/usopp.png">
    <img src="assets/one-piece/crew/usopp.gif" width="32%" alt="Usopp taking aim with his slingshot">
  </picture></a>
  <a href="https://tenor.com/view/one-piece-sanji-cooking-gif-3886833217738828635"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/one-piece/crew/sanji.png">
    <img src="assets/one-piece/crew/sanji.gif" width="32%" alt="Sanji cooking in the galley">
  </picture></a>
</p>

*Wanted posters from the voyage so far. Each one leads to the real thing.*

<!-- projects:start -->
<a href="https://vantage-portfolio.netlify.app/"><img align="left" src="assets/projects/vantage.svg" width="420" alt="Vantage: money flows from three funds, one after another, into the same stock."></a>

<h3><img src="assets/names/vantage.svg" height="54" alt="Vantage"></h3>

**Won the SEBI Jury Award at Global Fintech Fest 2026**

Portfolio intelligence for Indian retail investors. It looks through every fund to the companies underneath and shows where you hold the same stock more than once.

Gemini explains the numbers. It is never allowed to calculate them.

**[Explore Vantage →](https://vantage-portfolio.netlify.app/)** · [Code](https://github.com/Hariharaaa/Vantage)

<sub>Next.js · TypeScript · Gemini · Puppeteer</sub><br clear="all">

<details>
<summary><b>Inside Vantage</b>: look-through, step by step</summary>
<br>

**How it works.** Vantage opens each fund, lists the companies inside it, and adds up every route your money takes to the same one.

```mermaid
flowchart TB
    holdings["Your holdings"]
    look["Look-through<br/>opens every fund"]
    engine{{"Analytics engine<br/>plain arithmetic"}}
    gemini["Gemini<br/>explains them"]
    dash["Dashboard<br/>score, overlap, findings"]
    pdf["Nine-section PDF<br/>Puppeteer"]
    holdings --> look
    look --> engine
    engine -->|"finished numbers only"| gemini
    gemini --> dash
    engine --> dash
    engine --> pdf
```

**Engineering decisions**
- Every score is a documented rule, and no trained model touches the numbers. The health score, from 0 to 100, is arithmetic you can redo by hand from the published method.
- Every result carries its own explanation, written at the moment it is calculated.

**The hard part.** Fund factsheets list only the top holdings. Vantage says how much of the portfolio it could see, 42.1% in the bundled example, and reports overlap as a minimum: at least this much, never less.

**What it found.** In that example, HDFC Bank looks like 16.3% of the shares. Counting what the funds hold, it is 20.7%. All holdings in the prototype are synthetic, and Vantage is not an investment adviser.

</details>
<details>
<summary><b>Try it here</b>: spot the hidden overlap</summary>
<br>

*A made-up portfolio of ₹1,00,000. Northwind Bank is not a real company.*

| Fund | You put in | Share of the fund in Northwind Bank |
|:--|--:|--:|
| Fund A | ₹50,000 | 12% |
| Fund B | ₹30,000 | 10% |
| Fund C | ₹20,000 | 15% |

**How much of your money is really in Northwind Bank?** Pick one.

<details name="vantage-answer"><summary>15%, the largest of the three</summary>

Not quite. 15% is Fund C's share, and Fund C is the smallest part of your money.

</details>
<details name="vantage-answer"><summary>37%, all three added up</summary>

Not quite. Percentages of different amounts can't be added. Turn each one into rupees first.

</details>
<details name="vantage-answer"><summary>12%, once each fund is weighted</summary>

**That's it.** ₹6,000 through Fund A, ₹3,000 through Fund B and ₹3,000 through Fund C make **₹12,000, or 12% of everything you own**, in a bank you never chose to buy.

```mermaid
flowchart LR
    A["Fund A<br/>₹50,000 × 12%"] -->|"₹6,000"| N(["Northwind Bank<br/>₹12,000"])
    B["Fund B<br/>₹30,000 × 10%"] -->|"₹3,000"| N
    C["Fund C<br/>₹20,000 × 15%"] -->|"₹3,000"| N
```

</details>

</details>

<img src="assets/rope.svg" width="100%" alt="">

<a href="https://yonder-the-space.vercel.app"><img align="right" src="assets/projects/yonder.svg" width="420" alt="Yonder: a lander crosses a turning galaxy, touches down on a planet and plants a flag."></a>

<h3><img src="assets/names/yonder.svg" height="54" alt="Yonder"></h3>

**Holds 640 billion stars and stores none of them**

A space game that runs in the browser. Fly a lander between planets, dock with a spinning station and plant your flag on a star.

It runs the same code as the blockchain, so any star can be checked against the chain.

**[Play Yonder →](https://yonder-the-space.vercel.app)**

<sub>Three.js · TypeScript · Gno · WebAssembly</sub><br clear="all">

<details>
<summary><b>Inside Yonder</b>: a universe you can recompute</summary>
<br>

**How it works.** Every star, planet and orbit is worked out from its coordinates. Nothing is looked up, because nothing is stored.

```mermaid
flowchart TB
    pkg["One Gno package<br/>the rules of the universe"]
    wasm["Compiled to<br/>WebAssembly"]
    chain["Deployed on a<br/>Gno.land testnet"]
    browser["Browser<br/>draws your star"]
    ask{{"Ask the chain<br/>compare every value"}}
    pkg --> wasm
    pkg --> chain
    wasm --> browser
    browser --> ask
    chain --> ask
```

**Engineering decisions**
- The browser and the blockchain run the same code, so they can't quietly drift apart.
- "Ask the chain" sends the same question to a node and compares the answers value by value.
- Flying is free and needs no account. Only claiming a star needs a wallet.

**The hard part.** A lander in real space is difficult to fly. Flight assist slows your fall, holds your nose and matches the station's spin, and you can still do it all by hand.

Built for the Gnome Tavern Hackathon.

</details>
<details>
<summary><b>Try it here</b>: take on three missions</summary>
<br>

**[Open Yonder →](https://yonder-the-space.vercel.app)** in another tab, then try these in order.

<details name="yonder-mission"><summary><b>Mission 1:</b> land on a planet</summary>

Fly with <kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd> and steer with the arrow keys. Within 20 km, press <kbd>L</kbd>. To do it yourself, let go and let flight assist slow your fall, or hold <kbd>R</kbd> to hover.

**Done when** the legs touch the ground.

</details>
<details name="yonder-mission"><summary><b>Mission 2:</b> dock with the spinning station</summary>

Point at the hub. Slide with <kbd>A</kbd> <kbd>D</kbd> and <kbd>R</kbd> <kbd>F</kbd> until you are on axis, then close in under 15 m/s. <kbd>Space</kbd> brakes.

**Done when** the tank fills. After the first docking, fuel is no limit.

</details>
<details name="yonder-mission"><summary><b>Mission 3:</b> catch the blockchain agreeing with you</summary>

Find the star for your name, then ask the chain about it. Your browser and a node work it out separately.

**Done when** every value matches. Planting a flag there needs a wallet.

</details>

</details>

<img src="assets/rope.svg" width="100%" alt="">

<a href="https://levee-pi.vercel.app/"><img align="left" src="assets/projects/levee.svg" width="420" alt="LEVee: a hurricane 72 hours out. Payments reach four responders on the coast before the 48 and 24 hour marks."></a>

<h3><img src="assets/names/levee.svg" height="54" alt="LEVee"></h3>

**Pays responders up to 72 hours before landfall**

Donors pledge once. When a hurricane is forecast, vetted local groups are paid while there is still time to use the money.

Claude agents advise. Only published rules can move money, on PayPal's sandbox.

**[Watch LEVee →](https://youtu.be/SCKDH2wnVVg)** · [Website](https://levee-pi.vercel.app/) · [Code](https://github.com/Hariharaaa/LEVee)

<sub>Next.js · TypeScript · Claude · PayPal</sub><br clear="all">

<details>
<summary><b>Inside LEVee</b>: from forecast to payment</summary>
<br>

**How it works.** Five Claude agents read forecasts, propose splits and check receipts. One Policy Engine, with fixed published rules, is the only part that can charge or pay.

```mermaid
flowchart TB
    feeds["Forecasts<br/>GDACS, NHC, GloFAS"]
    sentinel["Sentinel<br/>confidence score"]
    alloc["Allocator<br/>proposes a split"]
    policy{{"Policy Engine<br/>fixed rules"}}
    donors["Donors"]
    resp["Vetted responders"]
    verify["Verifier"]
    feeds --> sentinel
    sentinel --> policy
    alloc --> policy
    policy -->|"notice, 60 min to skip"| donors
    policy -->|"PayPal payout"| resp
    resp -->|"receipts, photos"| verify
    verify --> policy
```

**Engineering decisions**
- 40% of a pledge goes out before landfall. The rest follows only when a responder's proof passes.
- Agents get read-only PayPal tools. A person approves every responder, and any tranche over $1,000.
- If the Allocator proposes something the rules refuse, the money is split equally instead.

**The hard part.** Paying early means acting on a forecast that could be wrong. So the trigger needs three things at once: an Orange or Red alert, landfall within 72 hours, and a confidence of 70 or more.

**What it did.** Replaying Hurricane Helene from its real forecasts, responders were paid 53 hours before landfall, for about $0.035 in model usage. Payments run on PayPal's sandbox, so no real money moved.

</details>
<details>
<summary><b>Try it here</b>: explore the decision</summary>
<br>

*A made-up storm. The rules are LEVee's real ones.*

> **Storm Ines.** Orange alert. Landfall forecast in 60 hours. Sentinel's confidence is **64**. Early pledges add up to **$2,000**.

**You are the Policy Engine. What do you do?**

<details name="levee-choice"><summary>Pay now, people need it</summary>

**The rules say no.** The alert and the timing pass, but confidence has to reach 70. A payment on a weak forecast is money the next storm won't have.

</details>
<details name="levee-choice"><summary>Hold, and look again at the next forecast</summary>

**Right.** Six hours later the track firms up: landfall in 54 hours, confidence **82**. All three rules pass.

1. Donors get a notice and 60 minutes to skip.
2. 40% is charged: **$800** of the $2,000.
3. That is under $1,000, so no extra approval is needed.
4. Vetted responders are paid about **53 hours before landfall**.
5. The other $1,200 waits for their receipts.

</details>
<details name="levee-choice"><summary>Ask the AI to decide</summary>

**It can't.** Sentinel can raise or lower its confidence, and that is all. No agent has a tool that moves money.

</details>

</details>

<img src="assets/rope.svg" width="100%" alt="">

<a href="https://kavrix-blond.vercel.app/"><img align="right" src="assets/projects/kavrix.svg" width="420" alt="Kavrix, simulated view: a drone watches a crowd pack together while the crush risk climbs from moderate to high."></a>

<h3><img src="assets/names/kavrix.svg" height="54" alt="Kavrix"></h3>

**Warns officers as a crowd turns dangerous**

It counts people in drone footage and turns density and movement into a crush-risk score from 0 to 100.

Built by a team of four for CipherCop 2026, on recorded footage with simulated drones.

**[Explore Kavrix →](https://kavrix-blond.vercel.app/)** · [Code](https://github.com/Hariharaaa/Kavrix)

<sub>Python · YOLOv8 · FastAPI · React</sub><br clear="all">

<details>
<summary><b>Inside Kavrix</b>: early warnings, private faces, signed evidence</summary>
<br>

**How it works.** Two AI pipelines feed one backend. Every event is hashed, sealed and pushed live to the officer's map.

```mermaid
flowchart TB
    video["Recorded drone<br/>footage"]
    crowd["Crowd AI<br/>density, motion, risk"]
    face["Face AI<br/>consented watchlist"]
    api{{"FastAPI backend<br/>hash chain, signing"}}
    map["Command map<br/>React"]
    officer["Officer<br/>confirms, resolves"]
    video --> crowd
    video --> face
    crowd --> api
    face -->|"suggestion only"| api
    api -->|"live"| map
    api --> officer
```

**Engineering decisions**
- The crowd model corrects for the drone's own movement, so a turning camera doesn't look like a surge.
- Everyone not on the consented watchlist is pixelated, and nothing about them is stored. An officer confirms every match.
- Events are chained with SHA-256 and each run is signed with Ed25519, so tampering shows.

**The hard part.** A warning at the peak is too late. Kavrix estimates the time left until the risk turns high, and alerts officers before it does.

**What is simulated.** There is no drone hardware. Positions and flights are simulated. The AI ran on recorded footage.

</details>

<img src="assets/rope.svg" width="100%" alt="">

<a href="https://finotch.vercel.app/"><img align="left" src="assets/projects/finotch.svg" width="420" alt="Finotch: the MacBook notch opens into a music player, turns into a focus timer, then today's calendar, and closes."></a>

<h3><img src="assets/names/finotch.svg" height="54" alt="Finotch"></h3>

**Turns the MacBook notch into something useful**

A Mac app that opens when you hover the notch: music with synced lyrics, calendar, tasks, a focus timer and a shelf for files.

A real product, with a 7-day free trial, a one-time price and its own license server.

**[Try Finotch →](https://finotch.vercel.app/)** · [Guide](https://finotch.vercel.app/guide.html)

<sub>Swift · SwiftUI · Core Animation · Razorpay</sub><br clear="all">

<details>
<summary><b>Inside Finotch</b>: what lives in the notch</summary>
<br>

**How it works.** Hover the notch and it grows into a panel. Move away and it tucks back in, still showing what matters.

```mermaid
flowchart TB
    closed["Closed notch"]
    open{{"Open panel"}}
    pop["Pop-up"]
    closed -->|"hover"| open
    open -->|"move away"| closed
    closed -->|"something changes"| pop
    pop -->|"a moment later"| closed
```

**What's inside.** Synced lyrics, today's events with a Join button, a to-do list, a focus timer, a teleprompter under the camera, a volume slider for each app, and a shelf for files. It also shows Claude Code working, step by step.

**Design decisions**
- No Dock icon and no window. The countdown and the album cover stay beside the closed notch.
- On monitors without a notch, it becomes a floating island with the same tabs.
- Music, calendar, reminders and tasks stay on the Mac.

macOS 14 or later, on Apple Silicon and Intel.

</details>

<img src="assets/rope.svg" width="100%" alt="">

<a href="https://dusk-proj.netlify.app/"><img align="right" src="assets/projects/dusk.svg" width="420" alt="Dusk: reaction, tremor and speech signals enter a moon as its shadow clears. One answer comes out, fit for duty."></a>

<h3><img src="assets/names/dusk.svg" height="54" alt="Dusk"></h3>

**Shows a worker is fit for duty, not their health data**

A check before the shift, for jobs where a lapse is dangerous, like flying or surgery. Three short tests cover memory and reaction, steady hands, and speech.

Code decides the result. Claude only writes the briefing, and no scores go on the blockchain.

**[Explore Dusk →](https://dusk-proj.netlify.app/)** · [Code](https://github.com/Hariharaaa/DUSK)

<sub>Python · React · Claude · Midnight</sub><br clear="all">

<details>
<summary><b>Inside Dusk</b>: what stays private, what goes public</summary>
<br>

**How it works.** Code turns the three tests into four scores, and an average of 60 or more is fit for duty. The scores stay in Dusk's own database.

```mermaid
flowchart TB
    tests["Three short tests<br/>memory, hands, voice"]
    score{{"Scoring<br/>fixed rules"}}
    brief["Claude<br/>writes the briefing"]
    store["Private record"]
    chain["Midnight<br/>fingerprint and result"]
    pass["Readiness passport<br/>QR code"]
    tests --> score
    score --> brief
    score -->|"full scores"| store
    score -->|"SHA-256"| chain
    chain --> pass
```

**What goes on the blockchain.** The employee ID, fit or not fit, and a fingerprint of the full result. Nothing about reaction time, tremor or voice.

**Engineering decisions**
- Fingertips are measured against the palm, not the picture, so a shaky camera doesn't count as a shaky hand.
- Below 24 frames a second, the tremor test refuses to run instead of guessing.
- Only the holder of the owner key can write a record. A zero-knowledge proof checks the key without revealing it.

**The hard part.** Showing that a check happened, and that nobody edited it later, without publishing anyone's health data.

Built for Midnight's test networks. It is a screening tool, not a medical diagnosis.

</details>
<!-- projects:end -->

<!-- more:start -->
<details>
<summary><b>16 more projects</b>: Dropwise, Valter.ai, Pulmira AI, Carbon Predictor, ESG Controversy Detection and others</summary>
<br>

<a href="https://dropwise-three.vercel.app/"><img src="assets/projects/dropwise.svg" width="420" alt="Dropwise: AI requests, measured in water. Of 200 requests, 45 are answered from cache, 72 go to a small model and 83 to a large one."></a>

**AI and data**

- **[Dropwise](https://github.com/Hariharaaa/Dropwise)**: measures the water behind AI requests and cuts the waste, with 22.5% fewer model calls and 24.1% fewer tokens in a 200-request test that replayed recorded answers and repeated a quarter of its prompts · [Website](https://dropwise-three.vercel.app/) · [Video](https://youtu.be/qcdsdRbtRNA)
- **[Valter.ai](https://valterai.vercel.app/)**: stock research in plain English, built on Claude and TradingView charts
- **Pulmira AI**: a respiratory digital twin that links vitals to air quality and simulates what would help · Private, in progress
- **[Carbon Predictor](https://github.com/Hariharaaa/CarbonPredictor)**: estimates company Scope 1 and 2 emissions with XGBoost, explained with SHAP · [Website](https://carbonpredictor.streamlit.app/)
- **[ESG Controversy Detection](https://github.com/Hariharaaa/ControversyDetectionSystem)**: DistilBERT and FinBERT over news and SEC filings, with rolling risk scores
- **[Sakshyam](https://github.com/Hariharaaa/Sakshyam)**: evidence-checked early warning for urban crime trends, a team build for DATANYX'26
- **[AuthentiQ.ai](https://github.com/Hariharaaa/AuthentiQ.ai)**: document verification that flags fraud and anchors integrity on a blockchain
- **[CodexNightline](https://github.com/Hariharaaa/CodexNightline)**: designs and diagrams user-retention systems from a short brief
- **PrepareView**: AI interview practice for students, built with Flutter · Private

**Fintech**

- **[Dry Run](https://github.com/Hariharaaa/dryRun)**: replay a real NIFTY 50 crash with ₹10 lakh of virtual money
- **[TaxTrust](https://github.com/Hariharaaa/TAXTRUST)**: Indian income tax, computed line by line and sealed so an accountant can verify it
- **[Trust-Pay](https://github.com/Hariharaaa/Trust-Pay)**: money that can only be spent on the category it was meant for

**Web3**

- **[DisasterReliefRail](https://github.com/Hariharaaa/DisasterReliefRail)**: transparent aid payments through two Soroban contracts on Stellar testnet · [Website](https://disasterreliefrail.vercel.app/)
- **[FullMoon](https://github.com/Hariharaaa/Moonlight)**: sealed-bid auctions with zero-knowledge proofs, approved at Level 6 of the Midnight Builder Challenge · [Website](https://moonlight-nine-theta.vercel.app/)
- **[DHRW](https://github.com/Hariharaaa/DHRW)**: patient-controlled medical records with smart contracts and IPFS
- **[PollWithStellar](https://github.com/Hariharaaa/PollWithStellar)**: on-chain polls with live results on Stellar Testnet

</details>
<!-- more:end -->

## Achievements

<p align="center">
  <a href="https://tenor.com/view/anime-one-piece-nami-gif-19414840"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/one-piece/crew/nami.png">
    <img src="assets/one-piece/crew/nami.gif" width="32%" alt="Nami turning to smile">
  </picture></a>
  <a href="https://tenor.com/view/one-piece-robin-nico-robin-gif-708491990164890824"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/one-piece/crew/robin.png">
    <img src="assets/one-piece/crew/robin.gif" width="32%" alt="Nico Robin studying her books">
  </picture></a>
  <a href="https://tenor.com/view/one-piece-wano-tony-tony-chopper-chopper-chopper-one-piece-gif-7088103027212940095"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/one-piece/crew/chopper.png">
    <img src="assets/one-piece/crew/chopper.gif" width="32%" alt="Chopper cheering in Wano">
  </picture></a>
</p>

*The route so far. The big X marks the treasure.*

<!-- achievements:start -->
<picture>
  <source media="(max-width: 640px)" srcset="assets/timeline/timeline-mobile.svg">
  <img src="assets/timeline/timeline.svg" width="100%" alt="Timeline. Jul 2026: Codex Nightline, participant, CodexNightline. Sep 2026: Midnight Builder Challenge, milestone completed, FullMoon. Sep 2026: SEBI Jury Award, award recipient, Vantage. Dec 2026: CipherCop 2026, project submitted, Kavrix. Dec 2026: DATANYX&#x27;26, participant, Sakshyam. Dec 2026: Gnome Tavern Hackathon, participant, Yonder.">
</picture>
<!-- achievements:end -->

## Experience

*Two ships of my own, and two where I joined the crew.*

- **Founder, WebReel Studio**: runs a freelance studio end to end: websites, mobile, branding and delivery
- **Founder, Valter.ai**: built an AI stock intelligence platform for research and portfolio analytics
- **AI Intern, Skilleareum**: agentic AI workflows and decentralized gamification, lifting engagement **20%**
- **Web Development Intern, Centaur Digital / TANSI**: production web systems, process efficiency up **40%**

**Credentials:** AWS Certified Cloud Practitioner · Cisco CCNA · ServiceNow Creator Studio · JLPT N5 Japanese

<details>
<summary><b>Stack</b>: Python, TypeScript, Swift, Next.js, FastAPI, Claude and more</summary>
<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack/languages-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/stack/languages-light.svg">
  <img src="assets/stack/languages-dark.svg" width="420" alt="Languages: Python, TypeScript, Swift, JavaScript, Dart, Rust">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack/frontend-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/stack/frontend-light.svg">
  <img src="assets/stack/frontend-dark.svg" width="420" alt="Frontend and mobile: Next.js, React, Tailwind CSS, Flutter, Figma">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack/backend-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/stack/backend-light.svg">
  <img src="assets/stack/backend-dark.svg" width="420" alt="Backend and databases: FastAPI, Flask, Node.js, PostgreSQL, Supabase">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack/ai-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/stack/ai-light.svg">
  <img src="assets/stack/ai-dark.svg" width="420" alt="AI and machine learning: Claude, Gemini, Hugging Face, MediaPipe, Streamlit">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack/cloud-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/stack/cloud-light.svg">
  <img src="assets/stack/cloud-dark.svg" width="420" alt="Cloud and infrastructure: AWS, Vercel, Docker, Firebase, GitHub Actions">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack/chain-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/stack/chain-light.svg">
  <img src="assets/stack/chain-dark.svg" width="420" alt="Blockchain and payments: Stellar, Midnight, Ethereum, IPFS, PayPal">
</picture>

</details>

## Activity

*The ship's log. It writes itself every few hours.*

<picture>
  <source media="(min-width: 641px) and (prefers-color-scheme: dark)" srcset="assets/generated/activity-dark.svg">
  <source media="(min-width: 641px) and (prefers-color-scheme: light)" srcset="assets/generated/activity-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/generated/activity-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/generated/activity-mobile-light.svg">
  <img src="assets/generated/activity-dark.svg" width="100%" alt="My public GitHub activity over the last 26 weeks, drawn as terrain, with my latest commit, recent projects and languages. Refreshed automatically.">
</picture>

## Contact

<p align="center">
  <a href="https://tenor.com/view/one-piece-franky-franky-one-piece-cyborg-super-gif-17815663716428955000"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/one-piece/crew/franky.png">
    <img src="assets/one-piece/crew/franky.gif" width="32%" alt="Franky striking his Super pose">
  </picture></a>
  <a href="https://tenor.com/view/one-piece-brook-brook-one-piece-skeleton-afro-gif-9582094898443622491"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/one-piece/crew/brook.png">
    <img src="assets/one-piece/crew/brook.gif" width="32%" alt="Brook laughing in his stage outfit">
  </picture></a>
  <a href="https://tenor.com/view/one-piece-jimbei-jinbe-knight-of-the-sea-first-son-of-the-sea-gif-23464785"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/one-piece/crew/jinbe.png">
    <img src="assets/one-piece/crew/jinbe.gif" width="32%" alt="Jinbe laughing with the crew">
  </picture></a>
</p>

Putting together a crew for an AI product, open source, a startup or a hackathon entry where details matter? Let's talk.

**[Portfolio](https://pre-portfolio-plum.vercel.app/)**&nbsp;· **[WebReel Studio](https://webreelstudio.vercel.app/)**&nbsp;· **[LinkedIn](https://linkedin.com/in/harihara-srinivas-05798b333)**&nbsp;· **[Email](mailto:harihara0328@gmail.com)**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/footer/footer-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/footer/footer-light.svg">
  <img src="assets/footer/footer-dark.svg" width="100%" alt="">
</picture>

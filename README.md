<!--
Everything between a start and an end marker is filled in from data/ by scripts/build_readme.py. The rest is written by hand.
Section links use #user-content-... because short ones like #work don't scroll on the profile page.
Images: desktop sources come first, because GitHub drops the width condition when a visitor forces a theme.
More in docs/MAINTAINING.md
-->

<picture>
  <source media="(min-width: 641px) and (prefers-color-scheme: dark)" srcset="assets/hero/hero-dark.svg">
  <source media="(min-width: 641px) and (prefers-color-scheme: light)" srcset="assets/hero/hero-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero/hero-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero/hero-mobile-light.svg">
  <img src="assets/hero/hero-dark.svg" width="100%" alt="Harihara Srinivas T. AI Systems Engineer, Full-Stack Developer, Founder. AI reads and explains. Code you can check makes the call.">
</picture>

[Work](#user-content-work) · [Principles](#user-content-principles) · [Recognition](#user-content-recognition) · [Experience](#user-content-experience) · [Toolkit](#user-content-toolkit) · [Activity](#user-content-activity) · [Contact](#user-content-contact)

I'm a computer science student in Chennai, India, and the founder of WebReel Studio and Valter.ai. I build across AI systems, fintech, climate technology, developer infrastructure and privacy.

Most of my work sits where a wrong answer costs something: relief money sent before a hurricane lands, a pilot cleared to fly, someone's savings. AI helps people see what is going on there. It doesn't get to decide.

**[Open the interactive version](https://hariharaaa.github.io/Hariharaaa/)** to try a working model of each project and see my GitHub activity.

## Work

<!-- projects:start -->
<h3><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/names/vantage-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/names/vantage-light.svg">
  <img src="assets/names/vantage-dark.svg" height="64" alt="Vantage">
</picture></h3>

**Won the SEBI Jury Award at Global Fintech Fest 2026.**

<p><a href="https://vantage-portfolio.netlify.app/"><picture>
  <source media="(min-width: 641px) and (prefers-color-scheme: dark)" srcset="assets/projects/vantage-dark.svg">
  <source media="(min-width: 641px) and (prefers-color-scheme: light)" srcset="assets/projects/vantage-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/vantage-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/vantage-mobile-light.svg">
  <img src="assets/projects/vantage-dark.svg" width="100%" alt="Vantage: a hundred lines run from three funds to thirteen companies. Twelve of them, from all three funds, end in the same bank.">
</picture></a></p>

Own three mutual funds and you may own the same bank three times without seeing it.

Portfolio intelligence for Indian retail investors. It looks through every fund to the companies underneath and shows where you hold the same stock more than once.

Gemini explains the numbers. It is never allowed to calculate them.

**[Explore Vantage](https://vantage-portfolio.netlify.app/)** · [Code](https://github.com/Hariharaaa/Vantage) &nbsp; <sub>Next.js · TypeScript · Gemini · Puppeteer</sub>

<details>
<summary><b>Case study</b>: look-through, step by step</summary>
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

---

<h3><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/names/yonder-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/names/yonder-light.svg">
  <img src="assets/names/yonder-dark.svg" height="64" alt="Yonder">
</picture></h3>

**Holds 640 billion stars and stores none of them.**

<p><a href="https://yonder-the-space.vercel.app"><picture>
  <source media="(min-width: 641px) and (prefers-color-scheme: dark)" srcset="assets/projects/yonder-dark.svg">
  <source media="(min-width: 641px) and (prefers-color-scheme: light)" srcset="assets/projects/yonder-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/yonder-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/yonder-mobile-light.svg">
  <img src="assets/projects/yonder-dark.svg" width="100%" alt="Yonder: a slowly turning galaxy. A lander flies from one planet to another, and one star is checked in the browser and on the blockchain.">
</picture></a></p>

Most game worlds ask you to trust a server. This one you can check.

A space game that runs in the browser. Fly a lander between planets, dock with a spinning station and plant your flag on a star.

It runs the same code as the blockchain, so any star can be checked against the chain.

**[Play Yonder](https://yonder-the-space.vercel.app)** &nbsp; <sub>Three.js · TypeScript · Gno · WebAssembly</sub>

<details>
<summary><b>Case study</b>: a universe you can recompute</summary>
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

---

<p><a href="https://levee-pi.vercel.app/"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/levee-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/levee-light.svg">
  <img src="assets/projects/levee-dark.svg" align="left" width="410" alt="LEVee, replayed with sandbox money: three rules pass while a hurricane is still at sea, and four responders on the coast are paid 53 hours before landfall.">
</picture></a></p>

<h3><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/names/levee-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/names/levee-light.svg">
  <img src="assets/names/levee-dark.svg" height="64" alt="LEVee">
</picture></h3>

**Pays responders up to 72 hours before landfall.**

Relief money usually arrives after the storm, when it can no longer help people prepare.

Donors pledge once. When a hurricane is forecast, vetted local groups are paid while there is still time to use the money.

Claude agents advise. Only published rules can move money, on PayPal's sandbox.<br clear="all">

**[Watch LEVee](https://youtu.be/SCKDH2wnVVg)** · [Website](https://levee-pi.vercel.app/) · [Code](https://github.com/Hariharaaa/LEVee) &nbsp; <sub>Next.js · TypeScript · Claude · PayPal</sub>

<details>
<summary><b>Case study</b>: from forecast to payment</summary>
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

---

<p><a href="https://kavrix-blond.vercel.app/"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/kavrix-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/kavrix-light.svg">
  <img src="assets/projects/kavrix-dark.svg" align="right" width="410" alt="Kavrix, simulated: seen from a drone, a crowd packs together. Contour lines show density, and one marks where the crush risk turns high.">
</picture></a></p>

<h3><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/names/kavrix-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/names/kavrix-light.svg">
  <img src="assets/names/kavrix-dark.svg" height="64" alt="Kavrix">
</picture></h3>

**Warns officers as a crowd turns dangerous.**

A crowd crush is hard to see from the ground until it has started.

Kavrix counts people in drone footage and turns density and movement into a crush-risk score from 0 to 100.

Built by a team of four for CipherCop 2026, on recorded footage with simulated drones.<br clear="all">

**[Explore Kavrix](https://kavrix-blond.vercel.app/)** · [Code](https://github.com/Hariharaaa/Kavrix) &nbsp; <sub>Python · YOLOv8 · FastAPI · React</sub>

<details>
<summary><b>Case study</b>: early warnings, private faces, signed evidence</summary>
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

---

<h3><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/names/finotch-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/names/finotch-light.svg">
  <img src="assets/names/finotch-dark.svg" height="64" alt="Finotch">
</picture></h3>

**Turns the MacBook notch into something useful.**

<p><a href="https://finotch.vercel.app/"><picture>
  <source media="(min-width: 641px) and (prefers-color-scheme: dark)" srcset="assets/projects/finotch-dark.svg">
  <source media="(min-width: 641px) and (prefers-color-scheme: light)" srcset="assets/projects/finotch-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/finotch-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/finotch-mobile-light.svg">
  <img src="assets/projects/finotch-dark.svg" width="100%" alt="Finotch: the MacBook notch opens into music with synced lyrics, a focus timer and today&#x27;s calendar, then closes with the countdown still showing.">
</picture></a></p>

The notch is dead space on a screen you look at all day.

A Mac app that opens when you hover the notch: music with synced lyrics, calendar, tasks, a focus timer and a shelf for files.

A real product, with a 7-day free trial, a one-time price and its own license server.

**[Try Finotch](https://finotch.vercel.app/)** · [Guide](https://finotch.vercel.app/guide.html) &nbsp; <sub>Swift · SwiftUI · Core Animation · Razorpay</sub>

<details>
<summary><b>Case study</b>: what lives in the notch</summary>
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

---

<p><a href="https://dusk-proj.netlify.app/"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/dusk-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/dusk-light.svg">
  <img src="assets/projects/dusk-dark.svg" align="left" width="410" alt="Dusk: voice, tremor and reaction signals stay above a horizon line. Below it, only the answer, fit for duty, and a fingerprint of the record go public.">
</picture></a></p>

<h3><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/names/dusk-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/names/dusk-light.svg">
  <img src="assets/names/dusk-dark.svg" height="64" alt="Dusk">
</picture></h3>

**Shows a worker is fit for duty, not their health data.**

Some jobs need proof that a person is fit to work today. Handing over their health data is the wrong way to give it.

A check before the shift, for jobs where a lapse is dangerous, like flying or surgery. Three short tests cover memory and reaction, steady hands, and speech.

Code decides the result. Claude only writes the briefing, and no scores go on the blockchain.<br clear="all">

**[Explore Dusk](https://dusk-proj.netlify.app/)** · [Code](https://github.com/Hariharaaa/DUSK) &nbsp; <sub>Python · React · Claude · Midnight</sub>

<details>
<summary><b>Case study</b>: what stays private, what goes public</summary>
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

<br>

<!-- more:start -->
<details>
<summary><b>16 more projects</b>: Dropwise, Valter.ai, Pulmira AI, Carbon Predictor, ESG Controversy Detection and others</summary>
<br>

<p><a href="https://dropwise-three.vercel.app/"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/dropwise-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/dropwise-light.svg">
  <img src="assets/projects/dropwise-dark.svg" width="100%" alt="Dropwise: of 200 requests, 45 are answered from cache, 72 go to a small model and 83 to a large one.">
</picture></a></p>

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

## Principles

**AI assists, rules decide.** Models read, summarise and propose. Anything that moves money or clears a person for work runs on published rules.

**Private, and still verifiable.** Dusk keeps health scores off the blockchain. Kavrix pixelates everyone who isn't on a consented watchlist. Both leave a record that shows tampering.

**Products need design and engineering.** Clear screens, plain errors, and limits stated where you'll read them.

**Complex systems should stay understandable.** Every case study above has a diagram, and says so when data is synthetic, a drone is simulated or money is on a test network.

<!-- principles:start -->
<picture>
  <source media="(min-width: 641px) and (prefers-color-scheme: dark)" srcset="assets/principles/principles-dark.svg">
  <source media="(min-width: 641px) and (prefers-color-scheme: light)" srcset="assets/principles/principles-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/principles/principles-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/principles/principles-mobile-light.svg">
  <img src="assets/principles/principles-dark.svg" width="100%" alt="Who makes the call. Vantage. What AI does: Gemini explains the result. What makes the call: Published arithmetic. How you check it: Redo any score by hand. LEVee. What AI does: Claude agents read forecasts. What makes the call: Three fixed rules. How you check it: Receipts release the rest. Kavrix. What AI does: Vision models score the crowd. What makes the call: An officer confirms. How you check it: Every run is signed. Dusk. What AI does: Claude writes the briefing. What makes the call: An average of 60 or more. How you check it: A public fingerprint. Yonder. What AI does: No part in the numbers. What makes the call: One set of code. How you check it: Ask the blockchain.">
</picture>
<!-- principles:end -->

## Recognition

<!-- achievements:start -->
<picture>
  <source media="(min-width: 641px) and (prefers-color-scheme: dark)" srcset="assets/timeline/timeline-dark.svg">
  <source media="(min-width: 641px) and (prefers-color-scheme: light)" srcset="assets/timeline/timeline-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/timeline/timeline-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/timeline/timeline-mobile-light.svg">
  <img src="assets/timeline/timeline-dark.svg" width="100%" alt="Timeline. Jul 2026: Codex Nightline, participant, CodexNightline. Sep 2026: Midnight Builder Challenge, milestone completed, FullMoon. Sep 2026: SEBI Jury Award, award recipient, Vantage. Dec 2026: CipherCop 2026, project submitted, Kavrix. Dec 2026: DATANYX&#x27;26, participant, Sakshyam. Dec 2026: Gnome Tavern Hackathon, participant, Yonder.">
</picture>
<!-- achievements:end -->

## Experience

**Founder**

- **WebReel Studio**: a freelance studio I run end to end, from websites and mobile apps to branding and delivery
- **Valter.ai**: an AI stock intelligence platform for research and portfolio analytics

**Internships**

- **AI Intern, Skilleareum**: agentic AI workflows and decentralized gamification, lifting engagement 20%
- **Web Development Intern, Centaur Digital / TANSI**: production web systems, with process efficiency up 40%

**Credentials**

AWS Certified Cloud Practitioner · Cisco CCNA · ServiceNow Creator Studio · JLPT N5 Japanese

## Toolkit

<!-- toolkit:start -->
<picture>
  <source media="(min-width: 641px) and (prefers-color-scheme: dark)" srcset="assets/toolkit/toolkit-dark.svg">
  <source media="(min-width: 641px) and (prefers-color-scheme: light)" srcset="assets/toolkit/toolkit-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/toolkit/toolkit-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/toolkit/toolkit-mobile-light.svg">
  <img src="assets/toolkit/toolkit-dark.svg" width="100%" alt="Toolkit. Languages: Python, TypeScript, Swift, JavaScript, Dart, Rust. Frontend and mobile: Next.js, React, Tailwind, Flutter, Figma. Backend and databases: FastAPI, Flask, Node.js, PostgreSQL, Supabase. Artificial intelligence: Claude, Gemini, Hugging Face, MediaPipe, Streamlit. Cloud and infrastructure: AWS, Vercel, Docker, Firebase, GitHub Actions. Blockchain and payments: Stellar, Midnight, Ethereum, IPFS, PayPal.">
</picture>
<!-- toolkit:end -->

## Activity

<!-- activity:start -->
<picture>
  <source media="(min-width: 641px) and (prefers-color-scheme: dark)" srcset="assets/generated/activity-dark.svg">
  <source media="(min-width: 641px) and (prefers-color-scheme: light)" srcset="assets/generated/activity-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/generated/activity-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/generated/activity-mobile-light.svg">
  <img src="assets/generated/activity-dark.svg" width="100%" alt="303 public contributions in the past year, across 19 public repositories. Mostly TypeScript, JavaScript, Python. Synced 29 Dec 2026, 04:01 UTC.">
</picture>

<b>Latest public commit</b><br><a href="https://github.com/Hariharaaa/pre-portfolio/commit/20fa780f3d1871454c2fbe9e421d822eb6d63aa7">Restore Arial Bold for the hero heading and nav</a><br><a href="https://github.com/Hariharaaa/pre-portfolio">pre-portfolio</a>, 23 Dec 2026

<b>Before that</b>
<ul>
<li>5 Dec, <a href="https://github.com/Hariharaaa/Kavrix">Kavrix</a>: <a href="https://github.com/Hariharaaa/Kavrix/commit/5b0afb4e5a03708e2386149c014cbf8daca359b2">Add Kavrix project files</a></li>
<li>3 Dec, <a href="https://github.com/Hariharaaa/Sakshyam">Sakshyam</a>: <a href="https://github.com/Hariharaaa/Sakshyam/commit/2cb9633b3896e234b1de304bfb361f6e553572db">Add Sakshyam prototype, README with screenshots, and demo video</a></li>
<li>24 Nov, <a href="https://github.com/Hariharaaa/dryRun">dryRun</a>: <a href="https://github.com/Hariharaaa/dryRun/commit/ad84632389ce6cdd3b0724b3138195a49e35399c">Redesign, real NIFTY data, and friend leagues</a></li>
<li>23 Nov, <a href="https://github.com/Hariharaaa/dryRun">dryRun</a>: <a href="https://github.com/Hariharaaa/dryRun/commit/6c66b77a1735c20e09af8807aa4139fae8e24fb2">Match reference typography and add frontend detail</a></li>
<li>16 Nov, <a href="https://github.com/Hariharaaa/LEVee">LEVee</a>: <a href="https://github.com/Hariharaaa/LEVee/commit/ad90ae56d1d8da2ec1fb838f5568065651bf4c15">Add live site link to README</a></li>
</ul>

<b>Recently active</b><br><a href="https://github.com/Hariharaaa/pre-portfolio">pre-portfolio</a> · <a href="https://github.com/Hariharaaa/Kavrix">Kavrix</a> · <a href="https://github.com/Hariharaaa/Sakshyam">Sakshyam</a> · <a href="https://github.com/Hariharaaa/dryRun">dryRun</a> · <a href="https://github.com/Hariharaaa/LEVee">LEVee</a>

<b>Releases</b><br>None published on GitHub yet.

<sub>Synced 29 Dec 2026, 04:01 UTC. Checked every hour and saved when something changes, or once a day when nothing does.</sub>
<!-- activity:end -->

## Contact

Building an AI product, a startup, or something open source where the details matter? Write to me.

**[Email](mailto:harihara0328@gmail.com)** · **[Interactive version](https://hariharaaa.github.io/Hariharaaa/)** · **[Portfolio](https://pre-portfolio-plum.vercel.app/)** · **[WebReel Studio](https://webreelstudio.vercel.app/)** · **[LinkedIn](https://linkedin.com/in/harihara-srinivas-05798b333)**

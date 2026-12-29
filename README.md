<!--
Everything between a start and an end marker is filled in from data/ by scripts/build_readme.py. The rest is written by hand.
Section links use #user-content-... because short ones like #work don't scroll on the profile page.
Images: desktop sources come first, because GitHub drops the width condition when a visitor forces a theme.
More in docs/MAINTAINING.md
-->

<!-- hero:start -->
<p><picture>
  <source media="(prefers-reduced-motion: no-preference) and (min-width: 1100px) and (prefers-color-scheme: dark)" srcset="assets/hero/hero-dark-motion.webp">
  <source media="(prefers-reduced-motion: no-preference) and (min-width: 1100px) and (prefers-color-scheme: light)" srcset="assets/hero/hero-light-motion.webp">
  <source media="(prefers-reduced-motion: no-preference) and (prefers-color-scheme: dark)" srcset="assets/hero/hero-mobile-dark-motion.webp">
  <source media="(prefers-reduced-motion: no-preference) and (prefers-color-scheme: light)" srcset="assets/hero/hero-mobile-light-motion.webp">
  <source media="(min-width: 1100px) and (prefers-color-scheme: dark)" srcset="assets/hero/hero-dark.webp">
  <source media="(min-width: 1100px) and (prefers-color-scheme: light)" srcset="assets/hero/hero-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero/hero-mobile-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero/hero-mobile-light.webp">
  <img src="assets/hero/hero-dark.webp" width="100%" alt="Harihara Srinivas T. AI Systems Engineer, Full-Stack Developer and Founder. I build systems that turn complex information into decisions people can verify. Beside the name floats a miniature world with four levels: a spacecraft in orbit, a coastal city with mountains and a hurricane offshore, a machine with three gates, and a network of glass sheets. One orange line runs through all of them.">
</picture></p>
<!-- hero:end -->

## About me

I design and build AI systems end to end, from the model behind them to the screen someone relies on. I'm a computer science student in Chennai, and the founder of WebReel Studio and Valter.ai.

Most of my work is in fintech, climate and privacy, where a wrong answer costs something: someone's savings, relief money before a hurricane, a pilot cleared to fly. So I split the job. AI reads and explains. The decision belongs to code that anyone can check.

**[View interactive portfolio](https://hariharaaa.github.io/Hariharaaa/)** · **[Explore selected work](#user-content-selected-work)** · **[Contact me](#user-content-contact)**

## Selected work

<!-- projects:start -->
<p><a href="https://vantage-portfolio.netlify.app/"><picture>
  <source media="(min-width: 1100px) and (prefers-color-scheme: dark)" srcset="assets/projects/vantage-dark.webp">
  <source media="(min-width: 1100px) and (prefers-color-scheme: light)" srcset="assets/projects/vantage-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/vantage-mobile-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/vantage-mobile-light.webp">
  <img src="assets/projects/vantage-dark.webp" width="100%" alt="Vantage, SEBI Jury Award at Global Fintech Fest 2026. A close look at the financial network under the world. Three glass rings stand for three funds. A hundred wires run down from them to thirteen companies, and twelve glowing ones end in the same bank: 12 percent of the money, held three ways. The portfolio is made up.">
</picture></a></p>

**Vantage won the SEBI Jury Award at Global Fintech Fest 2026.** Own three mutual funds and you may own the same bank three times without seeing it. Vantage opens each fund, lists the companies inside, and adds up every route your money takes to the same one.

Gemini explains the numbers and is never allowed to calculate them. Every score is published arithmetic you can redo by hand.

**[Explore Vantage](https://vantage-portfolio.netlify.app/)** · [Interactive walkthrough](https://hariharaaa.github.io/Hariharaaa/#vantage) · [Code](https://github.com/Hariharaaa/Vantage) &nbsp; <sub>Next.js · TypeScript · Gemini · Puppeteer</sub>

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

<p><a href="https://yonder-the-space.vercel.app"><picture>
  <source media="(min-width: 1100px) and (prefers-color-scheme: dark)" srcset="assets/projects/yonder-dark.webp">
  <source media="(min-width: 1100px) and (prefers-color-scheme: light)" srcset="assets/projects/yonder-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/yonder-mobile-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/yonder-mobile-light.webp">
  <img src="assets/projects/yonder-dark.webp" width="100%" alt="Yonder, a space game that runs in the browser. A small lander has left the miniature world on an orange trail and is heading for a planet. Half of the planet is mountains and sea, and the other half is the bare grid they are worked out from. 640 billion stars, none of them stored.">
</picture></a></p>

**Yonder holds 640 billion stars and stores none of them.** A space game that runs in the browser: fly a lander between planets, dock with a spinning station, plant your flag on a star. Every star, planet and orbit is worked out from its coordinates.

The browser and the blockchain run the same code, so you can pick any star and ask the chain whether it agrees.

**[Play Yonder](https://yonder-the-space.vercel.app)** · [Interactive walkthrough](https://hariharaaa.github.io/Hariharaaa/#yonder) &nbsp; <sub>Three.js · TypeScript · Gno · WebAssembly</sub>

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
  <source media="(min-width: 1100px) and (prefers-color-scheme: dark)" srcset="assets/projects/levee-dark.webp">
  <source media="(min-width: 1100px) and (prefers-color-scheme: light)" srcset="assets/projects/levee-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/levee-mobile-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/levee-mobile-light.webp">
  <img src="assets/projects/levee-dark.webp" width="100%" alt="LEVee, Hurricane Helene replayed over the miniature coast. The storm&#x27;s forecast track passes three numbered rings on its way to the city, one for each rule: an orange or red alert, landfall within 72 hours, confidence of 70 or more. Orange lines then carry money to the responders, 53 hours before landfall. The payouts are simulated on PayPal&#x27;s sandbox.">
</picture></a></p>

**LEVee pays responders up to 72 hours before landfall.** Relief money usually arrives after the storm. LEVee collects pledges once, watches the forecast, and pays vetted local groups while there is still time to use the money.

Claude agents advise, and only published rules can move money. Three of them have to pass at once. It runs on PayPal's sandbox, so no real money has moved.

**[Watch LEVee](https://youtu.be/SCKDH2wnVVg)** · [Interactive walkthrough](https://hariharaaa.github.io/Hariharaaa/#levee) · [Website](https://levee-pi.vercel.app/) · [Code](https://github.com/Hariharaaa/LEVee) &nbsp; <sub>Next.js · TypeScript · Claude · PayPal</sub>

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

<p><a href="https://hariharaaa.github.io/Hariharaaa/#work"><picture>
  <source media="(min-width: 1100px) and (prefers-color-scheme: dark)" srcset="assets/projects/compact-dark.webp">
  <source media="(min-width: 1100px) and (prefers-color-scheme: light)" srcset="assets/projects/compact-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/projects/compact-mobile-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/projects/compact-mobile-light.webp">
  <img src="assets/projects/compact-dark.webp" width="100%" alt="Three more. Kavrix: a drone over a crowded square, where the most tightly packed figures glow orange. Finotch: a laptop whose notch has opened into a panel with sound bars and a focus timer. Dusk: test results sit unreadable under a smoked glass dome, and only a tick and a fingerprint are out in the open.">
</picture></a></p>

**Kavrix warns officers as a crowd turns dangerous.** It counts people in drone footage and turns density and movement into a crush-risk score from 0 to 100. Built by a team of four for CipherCop 2026, on recorded footage with simulated drones. Everyone who isn't on a consented watchlist is pixelated, and each run is signed so tampering shows.

**[Explore Kavrix](https://kavrix-blond.vercel.app/)** · [Interactive walkthrough](https://hariharaaa.github.io/Hariharaaa/#kavrix) · [Code](https://github.com/Hariharaaa/Kavrix) &nbsp; <sub>Python · YOLOv8 · FastAPI · React</sub>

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

**Finotch turns the MacBook notch into something useful.** Hover, and it opens: music with synced lyrics, calendar, tasks, a focus timer and a shelf for files. It's a real product, with a 7-day free trial, a one-time price and its own license server. There is no window and no Dock icon, and your music, calendar and tasks stay on the Mac.

**[Try Finotch](https://finotch.vercel.app/)** · [Interactive walkthrough](https://hariharaaa.github.io/Hariharaaa/#finotch) · [Guide](https://finotch.vercel.app/guide.html) &nbsp; <sub>Swift · SwiftUI · Core Animation · Razorpay</sub>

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

**Dusk shows a worker is fit for duty, not their health data.** Privacy-preserving readiness screening, for jobs where a lapse is dangerous, like flying or surgery. Three short tests cover memory and reaction, steady hands, and speech. Code decides the result, Claude only writes the briefing, and no scores go on the blockchain.

**[Explore Dusk](https://dusk-proj.netlify.app/)** · [Interactive walkthrough](https://hariharaaa.github.io/Hariharaaa/#dusk) · [Code](https://github.com/Hariharaaa/DUSK) &nbsp; <sub>Python · React · Claude · Midnight</sub>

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

## Engineering philosophy

One rule runs through all of it: a model may read, summarise and propose, but it never gets the last word on money or people. The rest follows from that. Private data stays private and the result can still be verified. Limits are stated where you'll read them, including when data is synthetic, a drone is simulated or money is on a test network.

<!-- principles:start -->
<p><picture>
  <source media="(min-width: 1100px) and (prefers-color-scheme: dark)" srcset="assets/principles/principles-dark.svg">
  <source media="(min-width: 1100px) and (prefers-color-scheme: light)" srcset="assets/principles/principles-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/principles/principles-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/principles/principles-mobile-light.svg">
  <img src="assets/principles/principles-dark.svg" width="100%" alt="Who makes the call. Vantage. What AI does: Gemini explains the result. What makes the call: Published arithmetic. How you check it: Redo any score by hand. LEVee. What AI does: Claude agents read forecasts. What makes the call: Three fixed rules. How you check it: Receipts release the rest. Kavrix. What AI does: Vision models score the crowd. What makes the call: An officer confirms. How you check it: Every run is signed. Dusk. What AI does: Claude writes the briefing. What makes the call: An average of 60 or more. How you check it: A public fingerprint. Yonder. What AI does: No part in the numbers. What makes the call: One set of code. How you check it: Ask the blockchain.">
</picture></p>
<!-- principles:end -->

## Recognition

<!-- achievements:start -->
<p><picture>
  <source media="(min-width: 1100px) and (prefers-color-scheme: dark)" srcset="assets/timeline/award-dark.webp">
  <source media="(min-width: 1100px) and (prefers-color-scheme: light)" srcset="assets/timeline/award-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/timeline/award-mobile-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/timeline/award-mobile-light.webp">
  <img src="assets/timeline/award-dark.webp" width="100%" alt="Award recipient: SEBI Jury Award, Global Fintech Fest 2026, for Vantage, Sep 2026.">
</picture></p>
<p><picture>
  <source media="(min-width: 1100px) and (prefers-color-scheme: dark)" srcset="assets/timeline/timeline-dark.svg">
  <source media="(min-width: 1100px) and (prefers-color-scheme: light)" srcset="assets/timeline/timeline-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/timeline/timeline-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/timeline/timeline-mobile-light.svg">
  <img src="assets/timeline/timeline-dark.svg" width="100%" alt="Timeline. Jul 2026: Codex Nightline, participant, CodexNightline. Sep 2026: Midnight Builder Challenge, milestone completed, FullMoon. Dec 2026: CipherCop 2026, project submitted, Kavrix. Dec 2026: DATANYX&#x27;26, participant, Sakshyam. Dec 2026: Gnome Tavern Hackathon, participant, Yonder.">
</picture></p>
<!-- achievements:end -->

## Experience

**Founder, WebReel Studio**<br>
A freelance studio I run end to end, from websites and mobile apps to branding and delivery.

**Founder, Valter.ai**<br>
An AI stock intelligence platform for research and portfolio analytics.

**AI Intern, Skilleareum**<br>
Agentic AI workflows and decentralized gamification, lifting engagement 20%.

**Web Development Intern, Centaur Digital / TANSI**<br>
Production web systems, with process efficiency up 40%.

**Certifications**<br>
AWS Certified Cloud Practitioner · Cisco CCNA · ServiceNow Creator Studio · JLPT N5 Japanese

## Toolkit

<!-- toolkit:start -->
<p><picture>
  <source media="(min-width: 1100px) and (prefers-color-scheme: dark)" srcset="assets/toolkit/toolkit-dark.svg">
  <source media="(min-width: 1100px) and (prefers-color-scheme: light)" srcset="assets/toolkit/toolkit-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/toolkit/toolkit-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/toolkit/toolkit-mobile-light.svg">
  <img src="assets/toolkit/toolkit-dark.svg" width="100%" alt="Toolkit. Languages: Python, TypeScript, Swift, JavaScript, Dart, Rust. Frontend and mobile: Next.js, React, Tailwind, Flutter, Figma. Backend and databases: FastAPI, Flask, Node.js, Supabase, PostgreSQL. Artificial intelligence: Claude, Gemini, MediaPipe, Streamlit, Hugging Face. Cloud and infrastructure: AWS, Vercel, Docker, Firebase, GitHub Actions. Blockchain and payments: Stellar, Midnight, Ethereum, IPFS, PayPal.">
</picture></p>
<!-- toolkit:end -->

## Activity

<!-- activity:start -->
<p><picture>
  <source media="(min-width: 1100px) and (prefers-color-scheme: dark)" srcset="assets/generated/activity-dark.svg">
  <source media="(min-width: 1100px) and (prefers-color-scheme: light)" srcset="assets/generated/activity-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/generated/activity-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/generated/activity-mobile-light.svg">
  <img src="assets/generated/activity-dark.svg" width="100%" alt="311 public contributions in the past year, across 19 public repositories. Mostly TypeScript, JavaScript, Python. Synced 29 Dec 2026, 12:30 UTC.">
</picture></p>

<b>Latest public commit</b><br>23 Dec, <a href="https://github.com/Hariharaaa/pre-portfolio">pre-portfolio</a>: <a href="https://github.com/Hariharaaa/pre-portfolio/commit/20fa780f3d1871454c2fbe9e421d822eb6d63aa7">Restore Arial Bold for the hero heading and nav</a>

<details>
<summary>The ones before it</summary>
<ul>
<li>5 Dec, <a href="https://github.com/Hariharaaa/Kavrix">Kavrix</a>: <a href="https://github.com/Hariharaaa/Kavrix/commit/5b0afb4e5a03708e2386149c014cbf8daca359b2">Add Kavrix project files</a></li>
<li>3 Dec, <a href="https://github.com/Hariharaaa/Sakshyam">Sakshyam</a>: <a href="https://github.com/Hariharaaa/Sakshyam/commit/2cb9633b3896e234b1de304bfb361f6e553572db">Add Sakshyam prototype, README with screenshots, and demo video</a></li>
<li>24 Nov, <a href="https://github.com/Hariharaaa/dryRun">dryRun</a>: <a href="https://github.com/Hariharaaa/dryRun/commit/ad84632389ce6cdd3b0724b3138195a49e35399c">Redesign, real NIFTY data, and friend leagues</a></li>
<li>23 Nov, <a href="https://github.com/Hariharaaa/dryRun">dryRun</a>: <a href="https://github.com/Hariharaaa/dryRun/commit/6c66b77a1735c20e09af8807aa4139fae8e24fb2">Match reference typography and add frontend detail</a></li>
<li>16 Nov, <a href="https://github.com/Hariharaaa/LEVee">LEVee</a>: <a href="https://github.com/Hariharaaa/LEVee/commit/ad90ae56d1d8da2ec1fb838f5568065651bf4c15">Add live site link to README</a></li>
</ul>
</details>

<b>Recently active</b><br><a href="https://github.com/Hariharaaa/pre-portfolio">pre-portfolio</a> · <a href="https://github.com/Hariharaaa/Kavrix">Kavrix</a> · <a href="https://github.com/Hariharaaa/Sakshyam">Sakshyam</a> · <a href="https://github.com/Hariharaaa/dryRun">dryRun</a> · <a href="https://github.com/Hariharaaa/LEVee">LEVee</a>

<sub>Synced 29 Dec 2026, 12:30 UTC. Checked every hour and saved when something changes, or once a day when nothing does. This is a record of past work, not a sign that I'm online.</sub>
<!-- activity:end -->

## Contact

<!-- closing:start -->
<p><picture>
  <source media="(min-width: 1100px) and (prefers-color-scheme: dark)" srcset="assets/hero/closing-dark.webp">
  <source media="(min-width: 1100px) and (prefers-color-scheme: light)" srcset="assets/hero/closing-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero/closing-mobile-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero/closing-mobile-light.webp">
  <img src="assets/hero/closing-dark.webp" width="100%" alt="Building something where the details matter?">
</picture></p>
<!-- closing:end -->

An AI product, a startup, or something open source: write to me.

**[Email](mailto:harihara0328@gmail.com)** · **[Interactive portfolio](https://hariharaaa.github.io/Hariharaaa/)** · **[Personal site](https://pre-portfolio-plum.vercel.app/)** · **[WebReel Studio](https://webreelstudio.vercel.app/)** · **[LinkedIn](https://linkedin.com/in/harihara-srinivas-05798b333)**

<!-- Artwork is generated: edit scripts/build_assets.py, then run python3 scripts/build_assets.py -->

<!-- Desktop sources come first: GitHub drops the width condition when a visitor forces a theme. -->
<picture>
  <source media="(min-width: 641px) and (prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <source media="(min-width: 641px) and (prefers-color-scheme: light)" srcset="assets/hero-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-mobile-light.svg">
  <img src="assets/hero-dark.svg" width="100%" alt="Harihara Srinivas T. Full Stack Engineer, AI Systems, Founder.">
</picture>

I build AI products for decisions that are expensive to get wrong: when to fund a disaster response before it hits, whether a pilot is fit to fly, what a portfolio really holds. **AI reads and explains. Code you can check makes the call.**

I'm a third-year computer science student in Chennai, India, and the founder of WebReel Studio and Valter.ai. I work across agentic AI, fintech, climate, developer infrastructure and privacy, and I like the pace of a hackathon: idea to working product in days.

**[Portfolio](https://pre-portfolio-plum.vercel.app/)**&nbsp;· **[WebReel Studio](https://webreelstudio.vercel.app/)**&nbsp;· **[LinkedIn](https://linkedin.com/in/harihara-srinivas-05798b333)**&nbsp;· **[Email](mailto:harihara0328@gmail.com)**

## Selected work

<a href="https://vantage-portfolio.netlify.app/"><img src="assets/projects/vantage.svg" width="100%" alt="Vantage: see what your funds really own. Three investments looked through to their holdings, all reaching the same stock."></a>

### Vantage won the SEBI Jury Award at Global Fintech Fest 2026

Portfolio intelligence for Indian retail investors. It looks through every fund to the companies underneath and shows where you hold the same stock more than once.

Every score is a documented rule you can check. Gemini explains the numbers and is never allowed to calculate them.

Next.js · TypeScript · Gemini · Puppeteer<br>
**[Live webpage](https://vantage-portfolio.netlify.app/)** · **[Code](https://github.com/Hariharaaa/Vantage)**

<br>

<a href="https://yonder-the-space.vercel.app"><img src="assets/projects/yonder.svg" width="100%" alt="Yonder: 640 billion stars, computed, never stored. A spiral galaxy with a flight path to one star, marked with a flag."></a>

### Yonder holds 640 billion stars and stores none of them

A space game that runs in the browser. Fly a lander between planets, dock with a spinning station and plant your flag on a star. Every star, planet and orbit is worked out from its coordinates.

The browser runs the same code as the blockchain, compiled to WebAssembly, so you can check any star against the chain. Built for the Gnome Tavern Hackathon, on a Gno.land testnet.

Three.js · TypeScript · Gno · WebAssembly<br>
**[Play it](https://yonder-the-space.vercel.app)**

<br>

<a href="https://levee-pi.vercel.app/"><img src="assets/projects/levee.svg" width="100%" alt="LEVee: disaster aid that lands before the storm does. A hurricane's forecast track, with payments reaching responders on the coast 72 hours ahead."></a>

### LEVee pays responders up to 72 hours before landfall

Donors pledge once. When a hurricane is forecast, vetted local groups get the money while there is still time to use it. Five Claude agents read forecasts, propose splits and check receipts, but none of them can move money. Only a published set of rules can.

A full replay of Hurricane Helene costs about $0.035 in model usage. Payments run on PayPal's sandbox.

Next.js · TypeScript · Claude · PayPal<br>
**[Live webpage](https://levee-pi.vercel.app/)** · **[Video](https://youtu.be/SCKDH2wnVVg)** · **[Code](https://github.com/Hariharaaa/LEVee)**

<br>

<a href="https://kavrix-blond.vercel.app/"><img src="assets/projects/kavrix.svg" width="100%" alt="Kavrix: early warning for crowd crushes. A drone over a crowd, with density contours tightening around a high crush risk."></a>

### Kavrix warns officers as a crowd turns dangerous

It counts people in drone footage and turns density and movement into a crush-risk score from 0 to 100. Faces are checked only against a consented watchlist, everyone else is pixelated, and an officer confirms every match.

Events are hash-chained and each run is signed, so tampering shows. The AI ran on recorded footage, and the drones are simulated. Built by a team of four for CipherCop 2026.

Python · YOLOv8 · FastAPI · React<br>
**[Live webpage](https://kavrix-blond.vercel.app/)** · **[Code](https://github.com/Hariharaaa/Kavrix)**

<br>

<a href="https://finotch.vercel.app/"><img src="assets/projects/finotch.svg" width="100%" alt="Finotch: your MacBook's notch, put to work. A MacBook screen with the notch opened into a music player."></a>

### Finotch turns the MacBook notch into something useful

A Mac app that opens when you hover the notch: music with synced lyrics, calendar, tasks, a focus timer and a shelf for files. It also shows Claude Code working, step by step.

It's a real product with a 7-day free trial, a one-time price and its own license server.

Swift · SwiftUI · Core Animation · Razorpay<br>
**[Website](https://finotch.vercel.app/)** · **[Guide](https://finotch.vercel.app/guide.html)**

## More projects

<a href="https://dropwise-three.vercel.app/"><img src="assets/projects/dropwise.svg" width="420" alt="Dropwise: AI requests, measured in water. Of 200 requests, 45 are answered from cache, 72 go to a small model and 83 to a large one."></a>
<a href="https://github.com/Hariharaaa/DUSK"><img src="assets/projects/dusk.svg" width="420" alt="Dusk: fit for duty, proven without the health data. A biometric waveform enters a moon and leaves as a single proof."></a>

- **[Dropwise](https://github.com/Hariharaaa/Dropwise)**: measures the water behind AI requests and cuts the waste, with 22.5% fewer model calls and 24.1% fewer tokens in a 200-request test that replayed recorded answers and repeated a quarter of its prompts · [Live webpage](https://dropwise-three.vercel.app/) · [Video](https://youtu.be/qcdsdRbtRNA)
- **[Dusk](https://github.com/Hariharaaa/DUSK)**: pre-shift fitness checks for pilots and surgeons, proven on Midnight TestNet without revealing the health data
- **[Valter.ai](https://valterai.vercel.app/)**: stock research in plain English, built on Claude and TradingView charts
- **[DisasterReliefRail](https://github.com/Hariharaaa/DisasterReliefRail)**: transparent aid payments through two Soroban contracts on Stellar testnet · [Live webpage](https://disasterreliefrail.vercel.app/)
- **[FullMoon](https://github.com/Hariharaaa/Moonlight)**: sealed-bid auctions with zero-knowledge proofs, approved at Level 6 of the Midnight Builder Challenge · [Live webpage](https://moonlight-nine-theta.vercel.app/)
- **Pulmira AI**: a respiratory digital twin that links vitals to air quality and simulates what would help · Private, in progress

<details>
<summary><b>Eleven more</b>, from tax to public safety</summary>

<br>

**AI and data**

- **[Carbon Predictor](https://github.com/Hariharaaa/CarbonPredictor)**: estimates company Scope 1 and 2 emissions with XGBoost, explained with SHAP · [Live webpage](https://carbonpredictor.streamlit.app/)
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

- **[DHRW](https://github.com/Hariharaaa/DHRW)**: patient-controlled medical records with smart contracts and IPFS
- **[PollWithStellar](https://github.com/Hariharaaa/PollWithStellar)**: on-chain polls with live results on Stellar Testnet

</details>

## Stack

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

## Experience

| Role | What I did |
|:--|:--|
| **Founder**<br>WebReel Studio | Run a freelance studio end to end: websites, mobile, branding and client delivery |
| **Founder**<br>Valter.ai | Built an AI stock intelligence platform for investment research and portfolio analytics |
| **AI Intern**<br>Skilleareum | Built agentic AI workflows and decentralized gamification, lifting user engagement by **20%** |
| **Web Development Intern**<br>Centaur Digital / TANSI | Built production web systems and improved process efficiency by **40%** |

**Credentials:** AWS Certified Cloud Practitioner · Cisco CCNA · ServiceNow Creator Studio · JLPT N5 Japanese

## Activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Hariharaaa/Hariharaaa/output/github-contribution-grid-snake-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Hariharaaa/Hariharaaa/output/github-contribution-grid-snake.svg">
  <img src="https://raw.githubusercontent.com/Hariharaaa/Hariharaaa/output/github-contribution-grid-snake-dark.svg" width="100%" alt="My GitHub contributions over the past year">
</picture>

## Build something with me

If you're working on an AI product, an open-source project, a startup or a hackathon entry where the details matter, I'd like to hear about it.

**[Portfolio](https://pre-portfolio-plum.vercel.app/)**&nbsp;· **[WebReel Studio](https://webreelstudio.vercel.app/)**&nbsp;· **[LinkedIn](https://linkedin.com/in/harihara-srinivas-05798b333)**&nbsp;· **[Email](mailto:harihara0328@gmail.com)**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/footer-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/footer-light.svg">
  <img src="assets/footer-dark.svg" width="100%" alt="">
</picture>

**How it works.** Two AI pipelines feed one backend. Every event is hashed, sealed and pushed live to the officer's map.

{{flow}}

**Engineering decisions**
- The crowd model corrects for the drone's own movement, so a turning camera doesn't look like a surge.
- Everyone not on the consented watchlist is pixelated, and nothing about them is stored. An officer confirms every match.
- Events are chained with SHA-256 and each run is signed with Ed25519, so tampering shows.

**The hard part.** A warning at the peak is too late. Kavrix estimates the time left until the risk turns high, and alerts officers before it does.

**What is simulated.** There is no drone hardware. Positions and flights are simulated. The AI ran on recorded footage.

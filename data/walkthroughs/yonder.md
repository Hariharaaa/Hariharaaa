**How it works.** Every star, planet and orbit is worked out from its coordinates. Nothing is looked up, because nothing is stored.

{{flow}}

**Engineering decisions**
- The browser and the blockchain run the same code, so they can't quietly drift apart.
- "Ask the chain" sends the same question to a node and compares the answers value by value.
- Flying is free and needs no account. Only claiming a star needs a wallet.

**The hard part.** A lander in real space is difficult to fly. Flight assist slows your fall, holds your nose and matches the station's spin, and you can still do it all by hand.

Built for the Gnome Tavern Hackathon.

**How it works.** Code turns the three tests into four scores, and an average of 60 or more is fit for duty. The scores stay in Dusk's own database.

{{flow}}

**What goes on the blockchain.** The employee ID, fit or not fit, and a fingerprint of the full result. Nothing about reaction time, tremor or voice.

**Engineering decisions**
- Fingertips are measured against the palm, not the picture, so a shaky camera doesn't count as a shaky hand.
- Below 24 frames a second, the tremor test refuses to run instead of guessing.
- Only the holder of the owner key can write a record. A zero-knowledge proof checks the key without revealing it.

**The hard part.** Showing that a check happened, and that nobody edited it later, without publishing anyone's health data.

Built for Midnight's test networks. It is a screening tool, not a medical diagnosis.

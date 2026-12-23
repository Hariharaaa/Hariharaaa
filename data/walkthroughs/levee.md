**How it works.** Five Claude agents read forecasts, propose splits and check receipts. One Policy Engine, with fixed published rules, is the only part that can charge or pay.

{{flow}}

**Engineering decisions**
- 40% of a pledge goes out before landfall. The rest follows only when a responder's proof passes.
- Agents get read-only PayPal tools. A person approves every responder, and any tranche over $1,000.
- If the Allocator proposes something the rules refuse, the money is split equally instead.

**The hard part.** Paying early means acting on a forecast that could be wrong. So the trigger needs three things at once: an Orange or Red alert, landfall within 72 hours, and a confidence of 70 or more.

**What it did.** Replaying Hurricane Helene from its real forecasts, responders were paid 53 hours before landfall, for about $0.035 in model usage. Payments run on PayPal's sandbox, so no real money moved.

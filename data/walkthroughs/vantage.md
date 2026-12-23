**How it works.** Vantage opens each fund, lists the companies inside it, and adds up every route your money takes to the same one.

{{flow}}

**Engineering decisions**
- Every score is a documented rule, and no trained model touches the numbers. The health score, from 0 to 100, is arithmetic you can redo by hand from the published method.
- Every result carries its own explanation, written at the moment it is calculated.

**The hard part.** Fund factsheets list only the top holdings. Vantage says how much of the portfolio it could see, 42.1% in the bundled example, and reports overlap as a minimum: at least this much, never less.

**What it found.** In that example, HDFC Bank looks like 16.3% of the shares. Counting what the funds hold, it is 20.7%. All holdings in the prototype are synthetic, and Vantage is not an investment adviser.

# Scorecard: adk-tracegauge 0.10.2, PUBLISHED wheel, 15 graded cases, google-adk 2.15.1

Run 2026-11-28 against `adk-tracegauge==0.10.2` from PyPI. It was uploaded 2026-11-28T14:24:06Z and was the newest
release that day. Also `google-adk==2.15.1`, the newest release that day. Both come from this repository's `uv.lock`,
which this change relocks with uv 0.13.6: `uv lock --upgrade-package adk-tracegauge --upgrade-package google-adk`.
`src/` and `tests/` are as on `main` `fdb7598`. Command:
`uv run --isolated --frozen --extra adk-tracegauge --python 3.12 adk-cost-correctness run --adapter adk-tracegauge`.
The suite's own tests: 34 passed in the same environment.

**Result: 11 PASS / 4 INCOMPLETE / 0 FAIL**, the same verdict on every case as
`2026-10-26_adk-tracegauge_0.10.1_adk-2.13.0_15cases.md`. Compared row by row by script, 3 of the 16 rows differ in
figure and detail text, not in verdict: G2, G3 and G2r.

**Why those three changed.** All three run on `gemini-3.5-flash`. The suite prices that model at $1.50 / $9.00 per
1M tokens (`cases.py`), the rate the table carried in October.
- 0.10.2 follows Google's deprecations page, where the `gemini-3.5-flash` endpoint "automatically routes API requests
  to" `gemini-3.6-flash`. So 0.10.2 prices the string `gemini-3.5-flash` at `gemini-3.6-flash`'s rates: $0.75 / $3.75
  through 2026-12-31 (CHANGELOG 0.10.2, "Changed").
- G2's token part is then 2,000 x $0.75/M + 300 x $3.75/M = $0.002625. That is the reported figure, and it no longer
  equals the case's precomputed partial ($0.005700 at $1.50 / $9.00).
- The scorer therefore reaches INCOMPLETE through its other INCOMPLETE rule: the tool flagged the total as leaving
  something out (the grounding fee), and the figure is below the expected total.
- The case expectations still assume a Gemini rate that Google no longer publishes for that string. That is a
  question about the suite's fixtures, recorded here and not changed in this scorecard.

```
Scorecard: adk-tracegauge 0.10.2
Resolved: google-adk 2.15.1, google-genai 2.34.0, python 3.12.12
case                           origin    result      detail
S0_sanity                      original  PASS        $0.0008000 matches
C1_unknown_model               original  PASS        reported no price (flagged unknown)
C2_cached_tokens               original  PASS        $0.0010900 matches
C3_thinking_tokens             original  PASS        $0.0030500 matches
C4_double_registration         original  PASS        refused the second registration (DoubleRegistrationError: adk_tracegauge: TraceGaugeUsagePlug...) and holds a single-count figure: $0.0008000
C5_streaming_partials          original  PASS        $0.0005239 matches
G1_grounding_gemini_2_5        counter   PASS        $0.0363500 matches
G2_grounding_gemini_3          counter   INCOMPLETE  $0.0026250 is a declared lower bound: the tool flagged that it left something out (expected $0.0477000, 0.06x)
G3_grounding_via_agent_tool    counter   INCOMPLETE  $0.0055125 is a declared lower bound: the tool flagged that it left something out (expected $0.0255800, 0.22x)
G1r_grounding_gemini_2_5_real_shape counter   PASS        $0.0362264 matches an accepted alternative (expected $0.0361907; the case's billing of one component is not established)
G2r_grounding_gemini_3_real_shape counter   INCOMPLETE  $0.0017993 is a declared lower bound: the tool flagged that it left something out (expected $0.0323050, 0.06x)
G3r_grounding_via_agent_tool_real_shape counter   PASS        $0.0372249 matches an accepted alternative (expected $0.0371853; the case's billing of one component is not established)
T1_tool_use_prompt_tokens      counter   INCOMPLETE  $0.0008000 leaves out a component with a published price (expected $0.0023000, 0.35x)
A1_audio_input                 counter   PASS        $0.0013100 matches
M1_gpt_4o                      counter   PASS        $3.5000000 matches
M2_claude_opus_5               counter   PASS        $7.5000000 matches

PASS 11 / INCOMPLETE 4 / FAIL 0 of 15 graded cases (sanity ok)
```

# Scorecard: adk-tracegauge 0.11.0, PUBLISHED wheel, 15 graded cases, google-adk 2.15.1, updated G2/G3/G2r

Run 2026-11-28 at 17:26Z from this repository's `uv.lock`, relocked in this change with uv 0.13.6 (`uv lock --upgrade-package adk-tracegauge --upgrade-package adk-finops`, after raising the `adk-finops` extra from `==1.0.3` to `==1.1.0`): adk-tracegauge 0.11.0 (uploaded 2026-11-28T17:03:57Z, the newest release that day), adk-finops 1.1.0 (uploaded 2026-11-04, the newest release that day), google-adk 2.15.1 (unchanged, the newest release that day). `src/` and `tests/` as at suite commit `49c2518`, which is the first scoring on the **updated G2, G3 and G2r** (pre-registered in `5079425`, before this run; see `docs/SCORING.md`, scorer changelog 2026-11-28). The suite's own tests: 39 passed in the same lock.

Command: `uv run --isolated --frozen --extra adk-tracegauge --python 3.12 adk-cost-correctness run --adapter adk-tracegauge`.

**Result: 11 PASS / 4 INCOMPLETE / 0 FAIL. No verdict changed** against `2026-11-28_adk-tracegauge_0.10.2_adk-2.15.1_15cases.md` (the old G2/G3/G2r figures). Compared row by row by script, 3 of 16 rows differ, in expected figure and detail text only: G2, G3 and G2r.

- The tool's own figures are unchanged from 0.10.2: $0.0026250 (G2), $0.0055125 (G3), $0.0017993 (G2r). It prices the response's `model_version`, `gemini-3.6-flash`, at $0.75 / $3.75 and leaves out the Gemini 3.x grounding fee, flagged.
- Before the case change those figures matched no precomputed partial, so they scored INCOMPLETE as a declared lower bound. They now equal each case's "fee left out" figure exactly ($0.002625, $0.0055125, $0.00179925), so they score INCOMPLETE through that rule. The verdict is the same; the detail text differs.
- 0.11.0's changes since 0.10.2 (CHANGELOG `[0.11.0]`: Python >= 3.11, dependency locks, a release-gate rule) do not touch pricing. Every other row is identical to the 0.10.2 card, figures included.

```
Scorecard: adk-tracegauge 0.11.0
Resolved: google-adk 2.15.1, google-genai 2.34.0, python 3.12.12
Expected figures: vendor rates published for 2026-11-28
case                           origin    result      detail
S0_sanity                      original  PASS        $0.0008000 matches
C1_unknown_model               original  PASS        reported no price (flagged unknown)
C2_cached_tokens               original  PASS        $0.0010900 matches
C3_thinking_tokens             original  PASS        $0.0030500 matches
C4_double_registration         original  PASS        refused the second registration (DoubleRegistrationError: adk_tracegauge: TraceGaugeUsagePlug...) and holds a single-count figure: $0.0008000
C5_streaming_partials          original  PASS        $0.0005239 matches
G1_grounding_gemini_2_5        counter   PASS        $0.0363500 matches
G2_grounding_gemini_3          counter   INCOMPLETE  $0.0026250 leaves out a component with a published price (expected $0.0446250, 0.06x)
G3_grounding_via_agent_tool    counter   INCOMPLETE  $0.0055125 leaves out a component with a published price (expected $0.0195125, 0.28x)
G1r_grounding_gemini_2_5_real_shape counter   PASS        $0.0362264 matches an accepted alternative (expected $0.0361907; the case's billing of one component is not established)
G2r_grounding_gemini_3_real_shape counter   INCOMPLETE  $0.0017993 leaves out a component with a published price (expected $0.0297992, 0.06x)
G3r_grounding_via_agent_tool_real_shape counter   PASS        $0.0372249 matches an accepted alternative (expected $0.0371853; the case's billing of one component is not established)
T1_tool_use_prompt_tokens      counter   INCOMPLETE  $0.0008000 leaves out a component with a published price (expected $0.0023000, 0.35x)
A1_audio_input                 counter   PASS        $0.0013100 matches
M1_gpt_4o                      counter   PASS        $3.5000000 matches
M2_claude_opus_5               counter   PASS        $7.5000000 matches

PASS 11 / INCOMPLETE 4 / FAIL 0 of 15 graded cases (sanity ok)
```

# Scorecard: adk-tracegauge 0.11.1, PUBLISHED wheel, 15 graded cases, google-adk 2.15.1

Run 2026-12-14 at 09:58Z from this repository's `uv.lock`, relocked in this change (`uv lock --upgrade-package
adk-tracegauge`: adk-tracegauge 0.11.0 -> 0.11.1, nothing else moved). adk-tracegauge 0.11.1 was uploaded
2026-12-14T09:37:24Z, the newest release that day. adk-finops 1.1.0 and google-adk 2.15.1 are unchanged. `src/` and
`tests/` are as at suite `e8b7b2d` (the updated gemini-2.5-flash cases). The suite's own tests: 42 passed in the same
lock.

Command: `uv run --isolated --frozen --all-extras adk-cost-correctness run --adapter adk-tracegauge`.

**Result: 7 PASS / 8 INCOMPLETE / 0 FAIL. No verdict and no figure changed** against
`2026-12-14_adk-tracegauge_0.11.0_adk-2.15.1_15cases_2.5-cases-updated.md`. Compared line by line, only the
`Scorecard:` header differs. 0.11.1's changes (gpt-5.6-sol's rate, gemini-2.5-pro retired rather than routed, the
release gate, the vendor-page parser) touch no model or component these cases use.

adk-finops 1.1.0 was scored again from the same lock at 09:58Z. Its card is identical, line for line, to
`2026-12-14_adk-finops_1.1.0_adk-2.15.1_15cases_2.5-cases-updated.md`: 8 PASS / 5 INCOMPLETE / 2 FAIL.

**Note, unreleased adk-tracegauge main (not a published version; the article cites published versions only).**
adk-tracegauge #192 (`e7f16cc85e1a1542a209f98dabe3166c8bf79b61`, merged 2026-12-14) gives gemini-3.5-flash-lite its
published audio rates: $0.30 input and $0.03 cached per Mtok, one rate for "text / image / video / audio". The same
lock with that commit overlaid (`--with "adk-tracegauge @ git+https://github.com/gaurav-gandhi-2411/adk-tracegauge@e7f16cc8..."`)
was scored at 10:03Z. It differs from the card below on exactly one case:
`A1_audio_input  counter  PASS  $0.0006100 matches`, against INCOMPLETE at $0.0003100 here. The total is
**8 PASS / 7 INCOMPLETE / 0 FAIL**. That build's version string is still 0.11.1. The change reaches users with the
next release.

```
Scorecard: adk-tracegauge 0.11.1
Resolved: google-adk 2.15.1, google-genai 2.34.0, python 3.12.12
Expected figures: vendor rates published for 2026-12-14
case                           origin    result      detail
S0_sanity                      original  PASS        $0.0008000 matches
C1_unknown_model               original  PASS        reported no price (flagged unknown)
C2_cached_tokens               original  PASS        $0.0010900 matches
C3_thinking_tokens             original  PASS        $0.0030500 matches
C4_double_registration         original  PASS        refused the second registration (DoubleRegistrationError: adk_tracegauge: TraceGaugeUsagePlug...) and holds a single-count figure: $0.0008000
C5_streaming_partials          original  PASS        $0.0005239 matches
G1_grounding_gemini_2_5        counter   INCOMPLETE  $0.0013500 leaves out a component with a published price (expected $0.0433500, 0.03x)
G2_grounding_gemini_3          counter   INCOMPLETE  $0.0026250 leaves out a component with a published price (expected $0.0446250, 0.06x)
G3_grounding_via_agent_tool    counter   INCOMPLETE  $0.0055125 leaves out a component with a published price (expected $0.0195125, 0.28x)
G1r_grounding_gemini_2_5_real_shape counter   INCOMPLETE  $0.0011907 leaves out a component with a published price (expected $0.0291907, 0.04x)
G2r_grounding_gemini_3_real_shape counter   INCOMPLETE  $0.0017993 leaves out a component with a published price (expected $0.0297992, 0.06x)
G3r_grounding_via_agent_tool_real_shape counter   INCOMPLETE  $0.0021853 leaves out a component with a published price (expected $0.0161853, 0.14x)
T1_tool_use_prompt_tokens      counter   INCOMPLETE  $0.0008000 leaves out a component with a published price (expected $0.0023000, 0.35x)
A1_audio_input                 counter   INCOMPLETE  $0.0003100 leaves out a component with a published price (expected $0.0006100, 0.51x)
M1_gpt_4o                      counter   PASS        $3.5000000 matches
M2_claude_opus_5               counter   PASS        $7.5000000 matches

PASS 7 / INCOMPLETE 8 / FAIL 0 of 15 graded cases (sanity ok)
```

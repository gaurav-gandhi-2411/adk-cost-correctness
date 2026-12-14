# Scorecard: adk-tracegauge 0.11.0, PUBLISHED wheel, 15 graded cases, google-adk 2.15.1, updated gemini-2.5-flash cases

Run 2026-12-14 at 05:30Z from this repository's `uv.lock` (unchanged since suite `130d353`): adk-tracegauge 0.11.0 (the newest release that day), adk-finops 1.1.0 (the newest release that day), google-adk 2.15.1. `src/` and `tests/` as at suite commit `05989b0`, the commit that updated every gemini-2.5-flash case (pre-registered there, before this run; see `docs/SCORING.md`, scorer changelog 2026-12-14). The suite's own tests: 42 passed in the same lock.

Command: `uv run --isolated --frozen --all-extras adk-cost-correctness run --adapter adk-tracegauge`.

**Result: 7 PASS / 8 INCOMPLETE / 0 FAIL. Four verdicts changed** against
`2026-11-28_adk-tracegauge_0.11.0_adk-2.15.1_15cases_g-cases-updated.md` (11 / 4 / 0): G1, G1r, G3r and A1,
PASS -> INCOMPLETE. No FAIL.

- They changed on 2026-12-01, not with this case change. 0.11.0 prices a response that reports
  `gemini-2.5-flash` as `gemini-3.5-flash-lite` from 2026-12-01 (its `routed_from`), as the API now serves it. A
  re-score on 2026-12-14 on the OLD figures already gave the same 7 / 8 / 0 (oss-contrib
  `reports/autonomous/2026-12-14_scores/`). This card is the same run on the figures that describe what Google
  actually serves.
- G1, G1r and G3r: the tool prices the tokens and leaves out the Gemini 3.x grounding fee, flagged
  (`priced_by_adapter: false` for Gemini 3.x Google Search in its table). That is the same behaviour as on G2,
  G3 and G2r since 2026-11-28.
- A1: the tool reports $0.0003100, leaving out the 1,000 audio tokens, flagged. Its `gemini-3.5-flash-lite`
  entry carries no audio input rate, while Google publishes $0.30 for "text / image / video / audio" (read
  2026-12-14).
- adk-tracegauge `main` `43848efe` (unreleased; same version literal 0.11.0) gives a card identical to this one,
  line for line (scored the same way with `--with "adk-tracegauge @ git+...@43848efe..."`).

```
Scorecard: adk-tracegauge 0.11.0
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

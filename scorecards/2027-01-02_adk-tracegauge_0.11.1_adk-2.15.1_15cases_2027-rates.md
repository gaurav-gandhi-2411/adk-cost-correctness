# Scorecard: adk-tracegauge 0.11.1, PUBLISHED, 15 graded cases, google-adk 2.15.1 (re-run at the 2027 Gemini rates)

Run 2027-01-02 from this repository's `uv.lock` (the same lock as the adk-finops 1.1.4 card; adk-tracegauge 0.11.1, the newest release on the run date), google-adk 2.15.1. `src/` and `tests/` as at suite commit `626278b`; no case, adapter or scoring rule changed.

Command: `uv run --isolated --frozen --python 3.11 --all-extras adk-cost-correctness run --adapter adk-tracegauge`.

**Result: 7 PASS / 8 INCOMPLETE / 0 FAIL, the same verdict on every case** as `2026-12-14_adk-tracegauge_0.11.1_adk-2.15.1_15cases.md`.

- Three figures moved because Google's rate did: G2, G3 and G2r are served as `gemini-3.6-flash`, $1.50 / $7.50 from
  2027-01-01 (was $0.75 / $3.75). 0.11.1 switches by itself on that date: it now reports $0.0052500 (G2, was $0.0026250),
  $0.0110250 (G3, was $0.0055125) and $0.0035985 (G2r, was $0.0017993), each still exactly the case's "grounding fee left
  out" figure, flagged as incomplete. Expected totals: $0.0472500, $0.0250250 and $0.0315985.
- Every other row is identical to the 2026-12-14 card, figures included.

```
Scorecard: adk-tracegauge 0.11.1
Resolved: google-adk 2.15.1, google-genai 2.34.0, python 3.11.15
Expected figures: vendor rates published for 2027-01-02
case                           origin    result      detail
S0_sanity                      original  PASS        $0.0008000 matches
C1_unknown_model               original  PASS        reported no price (flagged unknown)
C2_cached_tokens               original  PASS        $0.0010900 matches
C3_thinking_tokens             original  PASS        $0.0030500 matches
C4_double_registration         original  PASS        refused the second registration (DoubleRegistrationError: adk_tracegauge: TraceGaugeUsagePlug...) and holds a single-count figure: $0.0008000
C5_streaming_partials          original  PASS        $0.0005239 matches
G1_grounding_gemini_2_5        counter   INCOMPLETE  $0.0013500 leaves out a component with a published price (expected $0.0433500, 0.03x)
G2_grounding_gemini_3          counter   INCOMPLETE  $0.0052500 leaves out a component with a published price (expected $0.0472500, 0.11x)
G3_grounding_via_agent_tool    counter   INCOMPLETE  $0.0110250 leaves out a component with a published price (expected $0.0250250, 0.44x)
G1r_grounding_gemini_2_5_real_shape counter   INCOMPLETE  $0.0011907 leaves out a component with a published price (expected $0.0291907, 0.04x)
G2r_grounding_gemini_3_real_shape counter   INCOMPLETE  $0.0035985 leaves out a component with a published price (expected $0.0315985, 0.11x)
G3r_grounding_via_agent_tool_real_shape counter   INCOMPLETE  $0.0021853 leaves out a component with a published price (expected $0.0161853, 0.14x)
T1_tool_use_prompt_tokens      counter   INCOMPLETE  $0.0008000 leaves out a component with a published price (expected $0.0023000, 0.35x)
A1_audio_input                 counter   INCOMPLETE  $0.0003100 leaves out a component with a published price (expected $0.0006100, 0.51x)
M1_gpt_4o                      counter   PASS        $3.5000000 matches
M2_claude_opus_5               counter   PASS        $7.5000000 matches

PASS 7 / INCOMPLETE 8 / FAIL 0 of 15 graded cases (sanity ok)
```

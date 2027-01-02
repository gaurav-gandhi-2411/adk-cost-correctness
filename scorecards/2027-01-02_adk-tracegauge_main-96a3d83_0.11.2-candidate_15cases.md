# Scorecard: adk-tracegauge `main` `96a3d83`, the 0.11.2 candidate (NOT published), 15 graded cases, google-adk 2.15.1

Run 2027-01-02 from this repository's `uv.lock` (the same lock as the adk-finops 1.1.4 card), with adk-tracegauge
replaced by a build of its `main` at `96a3d83f8d6d19c7541db63a871368f9aa021b61` (`--with <checkout>`; `__version__` still
reads 0.11.1 there, so the banner says 0.11.1; the imported module was checked to be that build: gemini-3.5-flash-lite
carries `audio_input_usd_per_mtok` 0.3 and gemini-3.6-flash `fetched_on` 2027-01-02, neither of which 0.11.1 has).
google-adk 2.15.1. `src/` and `tests/` as at suite commit `626278b`; no case, adapter or scoring rule changed.

Command: `uv run --isolated --frozen --python 3.11 --all-extras --with <adk-tracegauge checkout> adk-cost-correctness run --adapter adk-tracegauge`.

**Result: 8 PASS / 7 INCOMPLETE / 0 FAIL.** Against published 0.11.1 on the same day and lock
(`2027-01-02_adk-tracegauge_0.11.1_adk-2.15.1_15cases_2027-rates.md`, 7 / 8 / 0), one verdict moved and none got worse:

- **A1: INCOMPLETE -> PASS.** `main` prices gemini-3.5-flash-lite's audio input at its published $0.30 (adk-tracegauge
  #192); 0.11.1 leaves those tokens out, flagged.
- Every other row is identical to the 0.11.1 card, figures included.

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
A1_audio_input                 counter   PASS        $0.0006100 matches
M1_gpt_4o                      counter   PASS        $3.5000000 matches
M2_claude_opus_5               counter   PASS        $7.5000000 matches

PASS 8 / INCOMPLETE 7 / FAIL 0 of 15 graded cases (sanity ok)
```

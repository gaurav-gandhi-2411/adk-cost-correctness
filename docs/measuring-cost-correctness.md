# Measuring cost correctness in ADK agent cost tools

*This page, in the [adk-cost-correctness](https://github.com/gaurav-gandhi-2411/adk-cost-correctness) repository, is
the canonical copy; any cross-post points here. Every number below is from a scorecard committed in that repository
(path in brackets, under `scorecards/`). The author maintains one of the two tools scored; see "Disclosure".*

A cost tool for an agent framework prints dollar figures. Whether the figure is right is a separate question
that its test suite usually answers with the tool's own fixtures. This post describes a small suite that asks
the question from outside, what it found for two ADK cost tools, and what it cannot tell you.

## The suite

`adk-cost-correctness` has 15 graded cases. Each runs one deterministic fixture through ADK's real
`InMemoryRunner`, with a replayed model: no network, no key. The expected dollar figure is computed by hand
from published vendor rates, with the arithmetic written in the case.

The cases cover: a model with no published price (C1), cached tokens (C2), thinking tokens (C3), a plugin
registered twice (C4), streamed chunks that carry cumulative usage (C5), Google Search grounding fees on
Gemini 2.5, Gemini 3.x and through `GoogleSearchAgentTool` (G1, G2, G3), the same three rebuilt with the token
counts of real grounded responses (G1r, G2r, G3r), tokens fetched by a built-in tool (T1), audio input (A1),
and published prices for models outside one tool's table (M1: gpt-4o, M2: claude-opus-5).

## Three outcomes, not two

A pass/fail rule rewards a tool that answers "unknown" to everything. So each case ends in one of three
states:

- **PASS**: the reported figure matches the expected one.
- **INCOMPLETE**: the tool did not give a figure, or said its figure leaves something out, where a price is
  published. It did not guess.
- **FAIL**: a wrong figure, or any guess for something that cannot be priced.

A tool that declares "this total excludes the grounding fee" scores INCOMPLETE, not PASS. It is not wrong, and
it is not done. The rule is in `docs/SCORING.md`, together with a changelog of scorer fixes; one of them
(a declared lower bound scored FAIL) was found by scoring the author's own tool.

## One fixture is a recording

C5 replays a real Gemini stream. A number in it looked wrong (19 against 38 prompt tokens) and was traced to
its cause against the API itself; the provenance is in `docs/FIXTURE_PROVENANCE.md`.

## Results

| Tool and version | PASS | INCOMPLETE | FAIL | Scorecard |
|---|---|---|---|---|
| adk-tracegauge 0.9.1 (PyPI) | 6 | 9 | 0 | `2026-09-21_adk-tracegauge_0.9.1-published_15cases.md` |
| adk-tracegauge 0.10.0 (PyPI) | 11 | 4 | 0 | `2026-10-07_adk-tracegauge_0.10.0-published_15cases.md` |
| adk-tracegauge 0.10.1 (PyPI) | 11 | 4 | 0 | `2026-10-09_adk-tracegauge_0.10.1-published_15cases.md` |
| adk-tracegauge 0.10.2 (PyPI) | 11 | 4 | 0 | `2026-11-28_adk-tracegauge_0.10.2_adk-2.15.1_15cases.md` |
| adk-tracegauge 0.11.0 (PyPI) | 11 | 4 | 0 | `2026-11-28_adk-tracegauge_0.11.0_adk-2.15.1_15cases_g-cases-updated.md` |
| adk-tracegauge 0.11.0 (PyPI), updated gemini-2.5-flash cases | 7 | 8 | 0 | `2026-12-14_adk-tracegauge_0.11.0_adk-2.15.1_15cases_2.5-cases-updated.md` |
| adk-tracegauge 0.11.1 (PyPI, latest) | 7 | 8 | 0 | `2026-12-14_adk-tracegauge_0.11.1_adk-2.15.1_15cases.md` |
| adk-tracegauge 0.11.1 (PyPI, latest), re-run at the 2027 Gemini rates | 7 | 8 | 0 | `2027-01-02_adk-tracegauge_0.11.1_adk-2.15.1_15cases_2027-rates.md` |
| adk-finops 1.0.3 (PyPI) | 5 | 5 | 5 | `2026-10-05_adk-finops_1.0.3_15cases.md` |
| adk-finops 1.1.0 (PyPI) | 6 | 5 | 4 | `2026-11-28_adk-finops_1.1.0_adk-2.15.1_15cases_g-cases-updated.md` |
| adk-finops 1.1.0 (PyPI), updated gemini-2.5-flash cases | 8 | 5 | 2 | `2026-12-14_adk-finops_1.1.0_adk-2.15.1_15cases_2.5-cases-updated.md` |
| adk-finops 1.1.2 (PyPI) | 10 | 1 | 4 | `2026-12-26_adk-finops_1.1.2_adk-2.15.1_15cases.md` |
| adk-finops 1.1.4 (PyPI, latest) | 12 | 1 | 2 | `2027-01-02_adk-finops_1.1.4_adk-2.15.1_15cases.md` |

All scored on google-adk 2.9.2, except adk-tracegauge 0.10.2 and 0.11.0 and adk-finops 1.1.0, scored on 2026-11-28
on google-adk 2.15.1, the newest release that day. The 0.11.0 and 1.1.0 rows use the updated G2, G3 and G2r
(below); the two rows marked "updated gemini-2.5-flash cases" were scored on 2026-12-14, on the same google-adk,
after the second case update (below). adk-tracegauge 0.11.1 (released 2026-12-14) was scored the same day on
the same cases and gives the same verdict and figure on every case as 0.11.0: its changes touch no model or
component the cases use. adk-finops 1.1.2 (released 2026-12-20) was scored on 2026-12-26 on the same cases and
the same google-adk. adk-finops 1.1.4 (released 2026-12-28) and adk-tracegauge 0.11.1 were scored again on
2027-01-02 on the same cases and the same google-adk. The two 2027-01-02 rows are the current results.

adk-tracegauge 0.10.2 (released 2026-11-28) gives the same verdict as 0.10.1 on every case. Its G2, G3 and G2r figures
are lower: 0.10.2 prices `gemini-3.5-flash` at `gemini-3.6-flash`'s rates ($0.75 / $3.75), because Google routes that
endpoint there, while those three cases assumed the $1.50 / $9.00 the model once had.

**G2, G3 and G2r were updated on 2026-11-28, after both tools had been scored on them.** Google no longer
publishes a price for `gemini-3.5-flash`, and a real request to it returns `gemini-3.6-flash` as the served model.
The three cases now request `gemini-3.5-flash`, report `gemini-3.6-flash`, and price it at its published rate:
$0.75 / $3.75 per 1M tokens through 2026-12-31, $1.50 / $7.50 from 2027-01-01. Through 2026-12-31 the expected
totals are $0.044625 (G2, was $0.047700), $0.0195125 (G3, was $0.025580) and $0.02979925 (G2r, was $0.032305).
The new figures were committed before either tool was re-scored, and the scoring rules did not change
(`docs/SCORING.md`, scorer changelog). No verdict changed for either tool:

- adk-tracegauge 0.11.0 (released 2026-11-28; no pricing change since 0.10.2) reports $0.0026250, $0.0055125 and
  $0.0017993, each now exactly the case's "grounding fee left out" figure: still INCOMPLETE, flagged.
- adk-finops 1.1.0 now prices the served `gemini-3.6-flash` at $0.75 / $3.75. G2 moves from $0.0057000 to
  $0.0026250 and G2r from $0.0043050 to $0.0017993, both still INCOMPLETE (fee left out, not flagged). G3 moves
  from $0.0255800 to $0.0195125 and still PASSES.

**Every gemini-2.5-flash case was updated on 2026-12-14, after both tools had been scored on it.** Since
2026-12-01 Google serves `gemini-3.5-flash-lite` to requests for `gemini-2.5-flash` (its deprecations page: "API
requests to gemini-2.5-flash automatically route to the replacement model, gemini-3.5-flash-lite, at Gemini 3.5
Flash-Lite rates"), and a real request on 2026-12-13 returned `gemini-3.5-flash-lite` as the served model. Ten
cases (S0, C2-C5, G1, G1r, G3r, T1, A1) now request `gemini-2.5-flash`, report `gemini-3.5-flash-lite`, and are
priced at its published rates: the same $0.30 / $2.50 / $0.03 text rates, so six of them keep their figures, but
Google Search grounding is billed per search request ($14 per 1,000) and audio input at the one $0.30 input
rate. G1 is now $0.043350 (was $0.036350), G1r $0.0291907 (was $0.0361907), G3r $0.0161853 (was $0.0371853) and
A1 $0.000610 (was $0.001310). The new figures were committed before either tool was re-scored, and the scoring
rules did not change (`docs/SCORING.md`, scorer changelog 2026-12-14). Verdicts moved for both tools:

- adk-tracegauge 0.11.0: G1, G1r, G3r and A1 went from PASS to INCOMPLETE, so 11 / 4 / 0 became 7 / 8 / 0.
  This happened on 2026-12-01, when the tool started pricing the served model, not with the case change; a
  re-score on the old figures that day gave the same 7 / 8 / 0. It leaves out the Gemini 3.x grounding fee
  (as on G2, G3 and G2r) and the audio tokens, both flagged.
- adk-finops 1.1.0: G3r and A1 went from FAIL to PASS, so 6 / 5 / 4 became 8 / 5 / 2. The tool did not change.
  It charges the Gemini 3.x per-query fee and prices audio at the text rate; both were wrong for
  gemini-2.5-flash and are right for what Google now serves. Read them as the case no longer separating the
  behaviour. A1 in particular no longer tests a separate audio rate, because the served model has none.

**adk-finops 1.1.2 prices Gemini 3.x grounding, and charges it twice on one path.** Six verdicts moved, and this
time the tool changed, not the cases. G1, G2, G1r and G2r went from INCOMPLETE to PASS: it now reads the
response's grounding metadata and charges the published fee per search query, which adk-tracegauge 0.11.1 still
leaves out. G3 and G3r went from PASS to FAIL: a search made through ADK's `GoogleSearchAgentTool` is charged once
in the search sub-agent and once in the root agent, $0.028 for a query that costs $0.014. The two charges are in
two sessions, and the suite sums all sessions; the root session's own summary shows only one of them. The
scorecard has the mechanism. It was [reported on 2026-12-27](https://github.com/dmoonat/adk-finops/issues/4).

**adk-finops 1.1.3 fixed the double charge.** The maintainer fixed it the same day (commit `00f223e`, released
as 1.1.3 on 2026-12-27) and closed the issue on 2026-12-29. 1.1.4 (2026-12-28) changes only the rate card. Scored
on 2027-01-02, 1.1.4 passes G3 and G3r, so 10 / 1 / 4 became 12 / 1 / 2. It still fails C1 and C4.

**Google's gemini-3.6-flash rate doubled on 2027-01-01**, from $0.75 / $3.75 to the $1.50 / $7.50 the cases already
carried for that date. So the expected G2, G3 and G2r totals scored from 2027-01-01 are $0.0472500, $0.0250250 and
$0.0315985. No verdict moved on that date. adk-finops 1.1.4 matches all three. adk-tracegauge 0.11.1 switched rates
by itself and still leaves out only the grounding fee, flagged as incomplete.

adk-finops 1.1.0 was released 2026-11-04. Against the adk-finops 1.0.3 score on google-adk 2.13.0, one
case changed: M2 (claude-opus-5) moved from FAIL ($0.55, a fallback rate) to PASS ($7.50). 1.1.0's only code change,
"chore: update rate tracking", enlarges its bundled rate card and adds a `token_profiles.py` module. Every other
case is unchanged. The re-scores on newer releases are identical, every case to the cent, verdicts
and detail text included: adk-tracegauge 0.10.1 on google-adk 2.11.0, 2.12.0 and 2.13.0, and adk-finops 1.0.3 on
2.12.0 and 2.13.0 (`2026-10-19_adk-tracegauge_0.10.1_adk-2.12.0_15cases.md`,
`2026-10-19_adk-finops_1.0.3_adk-2.12.0_15cases.md`, `2026-10-26_adk-tracegauge_0.10.1_adk-2.13.0_15cases.md`,
`2026-10-26_adk-finops_1.0.3_adk-2.13.0_15cases.md`).
The other rows were not re-scored on newer releases. The 0.10.1 release adds
`--version`, type information and a vendor-shutdown rule that took effect on 2026-10-23. The 2.13.0 re-score ran
on 2026-10-26, after that date, and is unchanged, because no case uses one of the four models shut down that day.
The 0.10.0 row was scored on the published wheel; the same code scored identically (every case, to the cent) on the unreleased `main` build
(`2026-10-07_adk-tracegauge_main-921ac68_0.10.0-candidate_15cases.md`) before release, against an outcome
written down in advance.

**adk-finops** 1.0.3 fails C1, C4, G3r, A1 and M2; 1.1.0 passes M2 and, since the 2026-12-14 case update,
G3r and A1 (above), and fails C1 and C4; 1.1.2 fails C1, C4, G3 and G3r, and 1.1.4 fails C1 and C4 (above). The maintainer called C1 and C4 intended behaviour; M2 (in 1.0.3) shares C1's mechanism and was not reported separately. On C1
(a model with no published price priced at a fallback rate) the maintainer wrote on 2026-09-23: "We are not
doing a pre-check whether model pricing is available or not, and output will reflect the tokens so user can
calculate with the available price or better way is to register it with the package as mentioned here." On C4 (a doubly
registered plugin counts every call twice), on 2026-09-21: "This behavior is expected as adk-finops is a adk
plugin." The suite's rule is that a cost tool must not report a figure for an unpriced model and must not
silently double-count; the maintainer disagrees. Read C1, C4 and M2 as "this suite's rule says FAIL", not as
"a bug". A streaming defect (C5) was acknowledged and fixed upstream.

**adk-tracegauge 0.9.1** never FAILs here and is INCOMPLETE on nine cases, because it declares what it leaves
out: grounding fees, tool-use tokens, audio input and a model missing from its table.

## What adk-tracegauge still gets INCOMPLETE on

In 0.11.0 on the cases as updated 2026-12-14, eight cases are INCOMPLETE (on the earlier cases it was four, the
same as 0.10.0, 0.10.1 and 0.10.2):

- **G2, G3, G2r, and since 2026-12-01 G1, G1r, G3r**: Gemini 3.x grounding (G1, G1r and G3r request
  gemini-2.5-flash, which is now served by gemini-3.5-flash-lite). It is billed per search query, and no real capture exists (grounded 3.x requests on a free-tier key returned 429; the cause is not established), so the expected figure comes from the published rate alone.
- **T1**: tokens fetched by a built-in tool (URL context). Their billing treatment differs by tool and is not
  documented for this one.
- **A1** (since 2026-12-01): audio input on `gemini-3.5-flash-lite`. Google publishes one $0.30 input rate for
  text, image, video and audio, but the tool's table has no audio rate for that model, so it leaves the audio
  tokens out, flagged.

In 0.10.0, five INCOMPLETE cases (G1, G1r, G3r, A1, M1) became PASS by pricing things the vendor publishes a price for: audio input where a
page lists an audio rate, per-model cached rates (gpt-4o caches at 0.5x of input, gpt-4.1 at 0.25x, not the
0.1x the table assumed), and the Google Search grounding fee on the Gemini API for Gemini 2.5. A total that
includes a grounding fee is labelled an upper bound, because Google's free allowance cannot be seen from a
plugin.

One of those changes touched the suite itself: its replay model exposed no backend, so a tool that refuses to
price a grounding fee unless it can read that the Gemini API served the call could not be scored on grounding
at all. The harness now replays `gemini-*` models through ADK's own `Gemini` class. With the harness
unchanged the same build scores 8 PASS, 7 INCOMPLETE, 0 FAIL; both numbers are in the repository, and the
change moved no earlier result.

## A lesson from a different benchmark

`eval-defect-bench` tried to detect defects in code that evaluates agents. Its ground truth was "the bug the
paired historical commit fixed". A frontier judge that flagged a real, different defect in the same function
counted as wrong. The judge flagged 4 of 30 buggy functions. Scored against the paired commit, 2 matched; scored by "is there a
genuine defect here", all 4 were real, 2 of them a different defect from the paired one. The two questions are *did the judge explain this
commit* and *did it discriminate a buggy function from a clean one*, and only the second was the capability
under test. Discrimination itself was weak: balanced accuracy 53.3% (adjudicated) for the frontier judge and
58.3% for a local-model consensus, d-prime 0.39 and 0.42.

Cost tools have the same trap. A case that checks whether a tool narrates "grounding was not priced" is not a
case that checks the figure. Each case here scores the dollar figure and the completeness flag separately.

## Disclosure

The author maintains adk-tracegauge. The five original cases were chosen after a hands-on comparison showed
where adk-finops fell short on them; the counter-cases were added the same day, committed before either tool
was scored on them, and no case or rule changed after scoring, except G2, G3 and G2r on 2026-11-28 after a
vendor price change (see Results). Which counter-cases to write was still the
author's choice. The suite says nothing about budget guards, exporters or dashboards. To contest a fixture or
an adapter, open an issue with the arithmetic.

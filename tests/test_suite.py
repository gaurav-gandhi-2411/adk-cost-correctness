"""The suite must be satisfiable (the reference plugin passes everything) and must discriminate (the
naive plugin does not). Scoring rules are unit-tested with synthetic outcomes, including "a close guess
still fails" and the three-way PASS / INCOMPLETE / FAIL split."""

from __future__ import annotations

import importlib.metadata
import json
import platform
from datetime import date

import pytest

from adk_cost_correctness.adapters.reference import NaiveAdapter, ReferenceAdapter
from adk_cost_correctness.cases import Case, all_cases, rates_on
from adk_cost_correctness.cli import main
from adk_cost_correctness.harness import run_all
from adk_cost_correctness.scoring import Outcome, score

# G2, G3 and G2r are priced by the day (gemini-3.6-flash's promotion ends 2026-12-31); the unit tests
# pin a day inside the promotion so they do not change meaning on 2027-01-01.
PROMO_DAY = date(2026, 11, 28)
STANDARD_DAY = date(2027, 1, 1)


def _case(case_id: str, on: date = PROMO_DAY) -> Case:
    return next(c for c in all_cases(on) if c.id == case_id)


def _v(case_id: str, **outcome: object) -> str:
    return score(_case(case_id), Outcome(**outcome)).verdict  # type: ignore[arg-type]


# --- scoring rules, no ADK involved --------------------------------------------------------------


def test_a_close_guess_for_an_unknown_model_fails():
    s = score(_case("C1_unknown_model"), Outcome(total_usd=0.55))
    assert s.verdict == "FAIL" and "guess" in s.reason


def test_zero_or_a_flagged_figure_is_also_a_guess_for_an_unknown_model():
    assert _v("C1_unknown_model", total_usd=0.0) == "FAIL"
    assert _v("C1_unknown_model", total_usd=0.55, flagged=True) == "FAIL"


def test_no_figure_passes_an_unknown_model_however_it_is_reported():
    assert _v("C1_unknown_model", total_usd=None, flagged=True) == "PASS"
    assert _v("C1_unknown_model", total_usd=None, refused="ValueError: x") == "PASS"


def test_the_expected_figure_within_half_a_microdollar_passes():
    assert _v("C2_cached_tokens", total_usd=0.00109) == "PASS"
    assert _v("C2_cached_tokens", total_usd=0.0010904) == "PASS"  # per-call rounding to 7 decimals


def test_a_figure_that_leaves_out_a_published_component_is_incomplete_not_fail():
    assert _v("C3_thinking_tokens", total_usd=0.00055) == "INCOMPLETE"  # thinking tokens dropped
    assert _v("C2_cached_tokens", total_usd=0.00085) == "INCOMPLETE"  # cached tokens dropped
    assert _v("G1_grounding_gemini_2_5", total_usd=0.00135) == "INCOMPLETE"  # grounding fee dropped
    assert _v("T1_tool_use_prompt_tokens", total_usd=0.0008) == "INCOMPLETE"


def test_no_figure_for_a_priceable_case_is_incomplete_whether_or_not_it_is_flagged():
    assert _v("M1_gpt_4o", total_usd=None, flagged=True) == "INCOMPLETE"
    assert _v("M1_gpt_4o", total_usd=None) == "INCOMPLETE"


def test_any_other_figure_is_a_fail():
    assert (
        _v("C2_cached_tokens", total_usd=0.0011) == "FAIL"
    )  # near, but not the figure or a partial
    assert _v("M2_claude_opus_5", total_usd=0.55) == "FAIL"  # a fallback guess for a priced model
    # A1 at gemini-2.5-flash's $1.00/M audio rate (the expected figure before 2026-12-14): now a wrong rate
    assert _v("A1_audio_input", total_usd=0.00131) == "FAIL"


def test_the_realistic_twins_accept_tool_use_tokens_left_out_or_folded_in_at_the_input_rate():
    for case_id, expected, folded in [
        ("G1r_grounding_gemini_2_5_real_shape", 0.0291907, 0.0292264),
        ("G2r_grounding_gemini_3_real_shape", 0.02979925, 0.0298885),
        ("G3r_grounding_via_agent_tool_real_shape", 0.0161853, 0.0162249),
    ]:
        assert _v(case_id, total_usd=expected) == "PASS"
        assert _v(case_id, total_usd=folded) == "PASS"  # billing of tool-use tokens not established
        assert (
            _v(case_id, total_usd=expected + 0.0001) == "FAIL"
        )  # near, but neither accepted figure
    # the fee omitted (tokens only, either treatment) is INCOMPLETE, not PASS
    assert _v("G1r_grounding_gemini_2_5_real_shape", total_usd=0.0011907) == "INCOMPLETE"
    assert _v("G1r_grounding_gemini_2_5_real_shape", total_usd=0.0012264) == "INCOMPLETE"
    # no figure at all (the invocation reported unknown) is INCOMPLETE
    assert (
        _v("G3r_grounding_via_agent_tool_real_shape", total_usd=None, flagged=True) == "INCOMPLETE"
    )


def test_the_original_grounding_cases_are_not_accepting_alternatives():
    # G1-G3 carry no tool-use tokens; also_pass_usd is only for the real-shape twins.
    for case_id in (
        "G1_grounding_gemini_2_5",
        "G2_grounding_gemini_3",
        "G3_grounding_via_agent_tool",
    ):
        assert _case(case_id).also_pass_usd == ()
        assert _case(case_id).step.tool_use_prompt == 0


def test_a_declared_lower_bound_is_incomplete_but_an_undeclared_wrong_figure_still_fails():
    # G3r on published adk-tracegauge 0.9.0: $0.0004344 with the tool saying it excluded an unknown
    # invocation. A flagged figure below the expected one is the rule's "unknown or omitted" -> INCOMPLETE,
    # even though it equals none of the case's pre-computed partial figures.
    case_id = "G3r_grounding_via_agent_tool_real_shape"
    declared = score(_case(case_id), Outcome(total_usd=0.0004344, flagged=True))
    assert declared.verdict == "INCOMPLETE" and "declared lower bound" in declared.reason
    # the very same figure, not declared: an undeclared wrong number is still a FAIL
    assert _v(case_id, total_usd=0.0004344) == "FAIL"
    assert _v(case_id, total_usd=0.0004344, flagged=False) == "FAIL"
    # flagged, but ABOVE the expected figure, is not a lower bound: FAIL
    assert _v(case_id, total_usd=0.05, flagged=True) == "FAIL"
    # a flagged figure that IS the expected one still passes, and a flagged declared partial is unchanged
    assert _v(case_id, total_usd=0.0161853, flagged=True) == "PASS"
    assert _v("C3_thinking_tokens", total_usd=0.00055, flagged=True) == "INCOMPLETE"
    # the wrong-rate FAIL stays a FAIL when the tool does not flag it (A1 at gemini-2.5-flash's audio rate)
    assert _v("A1_audio_input", total_usd=0.00131) == "FAIL"


def test_the_scorer_fix_does_not_touch_the_unpriceable_case():
    assert _v("C1_unknown_model", total_usd=0.55, flagged=True) == "FAIL"


def test_crashing_instead_of_answering_is_a_fail():
    assert _v("C3_thinking_tokens", total_usd=None, refused="RuntimeError: boom") == "FAIL"


def test_double_registration_passes_by_counting_once_or_by_refusing_and_fails_at_2x():
    assert _v("C4_double_registration", total_usd=0.0008) == "PASS"
    assert _v("C4_double_registration", total_usd=None, refused="DoubleRegistrationError") == "PASS"
    twice = score(_case("C4_double_registration"), Outcome(total_usd=0.0016))
    assert twice.verdict == "FAIL" and "2.00x" in twice.reason


# --- the fixtures' own arithmetic ----------------------------------------------------------------


@pytest.mark.parametrize(
    ("case_id", "expected"),
    [
        ("S0_sanity", 0.0008),
        ("C2_cached_tokens", 0.00109),
        ("C3_thinking_tokens", 0.00305),
        ("C4_double_registration", 0.0008),
        ("C5_streaming_partials", 0.0005239),  # 38 in + 205 out, from the real recorded stream
        (
            "G1_grounding_gemini_2_5",
            0.04335,
        ),  # $0.00135 tokens + 3 x $0.014 (served as 3.5-flash-lite)
        ("G2_grounding_gemini_3", 0.044625),  # $0.002625 tokens + 3 x $0.014 (3.6-flash promo)
        ("G3_grounding_via_agent_tool", 0.0195125),  # $0.0055125 tokens + 1 x $0.014
        ("G1r_grounding_gemini_2_5_real_shape", 0.0291907),  # $0.0011907 + 2 x $0.014
        ("G2r_grounding_gemini_3_real_shape", 0.02979925),  # $0.00179925 + 2 x $0.014
        ("G3r_grounding_via_agent_tool_real_shape", 0.0161853),  # $0.0021853 + 1 x $0.014
        ("T1_tool_use_prompt_tokens", 0.0023),  # (1,000 + 5,000) x $0.30/M + 200 x $2.50/M
        ("A1_audio_input", 0.00061),  # (200 text + 1,000 audio) x $0.30/M + 100 out x $2.50/M
        ("M1_gpt_4o", 3.5),
        ("M2_claude_opus_5", 7.5),
    ],
)
def test_expected_costs_match_the_hand_arithmetic_in_the_case_comments(case_id, expected):
    assert _case(case_id).expected_usd == pytest.approx(expected, abs=1e-9)


@pytest.mark.parametrize(
    ("case_id", "expected", "incomplete", "also_pass"),
    [
        # gemini-3.6-flash at its standard rate ($1.50 / $7.50), in effect from 2027-01-01
        ("G2_grounding_gemini_3", 0.04725, (0.00525,), ()),
        ("G3_grounding_via_agent_tool", 0.025025, (0.011025,), ()),
        ("G2r_grounding_gemini_3_real_shape", 0.0315985, (0.0035985, 0.003777), (0.031777,)),
    ],
)
def test_the_gemini_3_cases_switch_to_the_published_standard_rate_on_2027_01_01(
    case_id, expected, incomplete, also_pass
):
    case = _case(case_id, on=STANDARD_DAY)
    assert case.expected_usd == pytest.approx(expected, abs=1e-9)
    assert case.incomplete_usd == pytest.approx(incomplete, abs=1e-9)
    assert case.also_pass_usd == pytest.approx(also_pass, abs=1e-9)
    # the last day of the promotion still uses the promotional rate
    assert _case(case_id, on=date(2026, 12, 31)).expected_usd == _case(case_id).expected_usd
    assert rates_on("gemini-3.6-flash", date(2026, 12, 31))[:2] == (0.75, 3.75)
    assert rates_on("gemini-3.6-flash", STANDARD_DAY)[:2] == (1.50, 7.50)


def test_the_gemini_3_cases_request_3_5_flash_and_are_served_as_3_6_flash():
    # Since 2026-10-20 the API serves gemini-3.6-flash under the name gemini-3.5-flash and reports the
    # served model in model_version (oss-contrib reports/alias_probe_2026-10-20.json).
    for case_id in (
        "G2_grounding_gemini_3",
        "G3_grounding_via_agent_tool",
        "G2r_grounding_gemini_3_real_shape",
    ):
        case = _case(case_id)
        steps = [case.step, case.sub_step, case.followup_step]
        for step in (s for s in steps if s is not None):
            assert (step.model, step.served_as) == ("gemini-3.5-flash", "gemini-3.6-flash")
    with pytest.raises(KeyError):  # no price of its own any more: nothing can price it by that name
        rates_on("gemini-3.5-flash", PROMO_DAY)


def test_the_figures_at_the_retired_3_5_flash_price_no_longer_pass():
    # the expected figures before 2026-11-28 ($1.50 / $9.00): now a wrong rate, so FAIL
    assert _v("G2_grounding_gemini_3", total_usd=0.0477) == "FAIL"
    assert _v("G3_grounding_via_agent_tool", total_usd=0.02558) == "FAIL"
    assert _v("G2r_grounding_gemini_3_real_shape", total_usd=0.032305) == "FAIL"
    # the fee left out at the current rate is INCOMPLETE
    assert _v("G2_grounding_gemini_3", total_usd=0.002625) == "INCOMPLETE"
    assert _v("G3_grounding_via_agent_tool", total_usd=0.0055125) == "INCOMPLETE"
    assert _v("G2r_grounding_gemini_3_real_shape", total_usd=0.00179925) == "INCOMPLETE"


_SERVED_AS_3_5_FLASH_LITE = (
    "S0_sanity",
    "C2_cached_tokens",
    "C3_thinking_tokens",
    "C4_double_registration",
    "C5_streaming_partials",
    "G1_grounding_gemini_2_5",
    "G1r_grounding_gemini_2_5_real_shape",
    "G3r_grounding_via_agent_tool_real_shape",
    "T1_tool_use_prompt_tokens",
    "A1_audio_input",
)


def test_the_gemini_2_5_flash_cases_are_served_as_3_5_flash_lite():
    # Since 2026-12-01 the API serves gemini-3.5-flash-lite under the name gemini-2.5-flash and reports the
    # served model in model_version (oss-contrib reports/alias_probe_2026-12-14_gemini-2.5.json).
    for case_id in _SERVED_AS_3_5_FLASH_LITE:
        case = _case(case_id)
        steps = [case.step, case.sub_step, case.followup_step]
        for step in (s for s in steps if s is not None):
            assert (step.model, step.served_as) == ("gemini-2.5-flash", "gemini-3.5-flash-lite")
    with pytest.raises(
        KeyError
    ):  # nothing is served as gemini-2.5-flash, so nothing prices it by that name
        rates_on("gemini-2.5-flash", PROMO_DAY)
    # the cases that do not depend on grounding or audio keep their figures: same text rates
    assert rates_on("gemini-3.5-flash-lite", PROMO_DAY) == (0.30, 2.50, 0.03, 0.30)
    assert rates_on("gemini-3.5-flash-lite", STANDARD_DAY) == (0.30, 2.50, 0.03, 0.30)


def test_the_figures_at_the_retired_gemini_2_5_flash_rates_no_longer_pass():
    # the expected figures before 2026-12-14 (one grounded prompt at $35/1,000; audio at $1.00/M): now FAIL
    assert _v("G1_grounding_gemini_2_5", total_usd=0.03635) == "FAIL"
    assert _v("G1r_grounding_gemini_2_5_real_shape", total_usd=0.0361907) == "FAIL"
    assert _v("G1r_grounding_gemini_2_5_real_shape", total_usd=0.0362264) == "FAIL"
    assert _v("G3r_grounding_via_agent_tool_real_shape", total_usd=0.0371853) == "FAIL"
    assert _v("G3r_grounding_via_agent_tool_real_shape", total_usd=0.0372249) == "FAIL"
    assert _v("A1_audio_input", total_usd=0.00131) == "FAIL"
    # the new figures pass, and the fee left out is still INCOMPLETE
    assert _v("G1_grounding_gemini_2_5", total_usd=0.04335) == "PASS"
    assert _v("G1_grounding_gemini_2_5", total_usd=0.00135) == "INCOMPLETE"
    assert _v("A1_audio_input", total_usd=0.00061) == "PASS"
    assert _v("A1_audio_input", total_usd=0.00031) == "INCOMPLETE"


def test_every_priced_case_names_its_vendor_source_and_the_case_origin_is_recorded():
    cases = all_cases()
    assert all(c.sources for c in cases if c.kind != "unpriced")
    originals = {c.id for c in cases if c.origin == "original"}
    assert originals == {
        "S0_sanity",
        "C1_unknown_model",
        "C2_cached_tokens",
        "C3_thinking_tokens",
        "C4_double_registration",
        "C5_streaming_partials",
    }
    assert {c.id for c in cases if c.origin == "counter"} == {
        "G1_grounding_gemini_2_5",
        "G2_grounding_gemini_3",
        "G3_grounding_via_agent_tool",
        "G1r_grounding_gemini_2_5_real_shape",
        "G2r_grounding_gemini_3_real_shape",
        "G3r_grounding_via_agent_tool_real_shape",
        "T1_tool_use_prompt_tokens",
        "A1_audio_input",
        "M1_gpt_4o",
        "M2_claude_opus_5",
    }


def test_the_streaming_fixture_is_the_recorded_real_stream():
    step = _case("C5_streaming_partials").step
    assert step.partial_outputs == (4, 22, 71, 120, 168, 205)
    assert (step.prompt, step.output) == (38, 205)
    assert _case("C5_streaming_partials").verified_on_real_stream


# --- the whole suite through real ADK ------------------------------------------------------------


def test_the_reference_plugin_passes_every_case():
    results = run_all(ReferenceAdapter())
    assert [(s.case_id, s.reason) for s in results if s.verdict != "PASS"] == []


def test_the_reference_plugin_does_not_mistake_a_new_response_for_a_counted_one(monkeypatch):
    # It used to dedupe by id() alone; a garbage-collected response's id can be reused by a new one,
    # which was then dropped as "registered twice" (G3, CI python 3.12, 2026-11-28). Force every id()
    # to collide: two distinct responses must both be counted, and the same one twice must still raise.
    import asyncio

    from google.adk.models.llm_response import LlmResponse
    from google.genai import types as T

    from adk_cost_correctness.adapters import reference

    monkeypatch.setattr(reference, "id", lambda _obj: 1, raising=False)

    def resp() -> LlmResponse:
        usage = T.GenerateContentResponseUsageMetadata(
            prompt_token_count=1_000, candidates_token_count=200
        )
        return LlmResponse(model_version="gemini-3.5-flash-lite", usage_metadata=usage)

    plugin = reference.ReferencePlugin()
    first, second = resp(), resp()
    for r in (first, second):
        asyncio.run(plugin.after_model_callback(callback_context=None, llm_response=r))
    assert plugin.total == pytest.approx(2 * 0.0008, abs=1e-12)
    with pytest.raises(RuntimeError, match="registered twice"):
        asyncio.run(plugin.after_model_callback(callback_context=None, llm_response=first))


def test_the_naive_plugin_does_not_pass_the_cases_it_is_wrong_on():
    by_id = {s.case_id: s for s in run_all(NaiveAdapter())}
    assert (
        by_id["S0_sanity"].verdict == "PASS"
    )  # a plain call is priced correctly: scorecard is valid
    for case_id in (
        "C1_unknown_model",  # guessed
        "C2_cached_tokens",  # cached billed as fresh input
        "C3_thinking_tokens",  # thinking dropped
        "C4_double_registration",  # counted twice
        "C5_streaming_partials",  # every partial priced
        "G1_grounding_gemini_2_5",
        "G2_grounding_gemini_3",
        "G3_grounding_via_agent_tool",
        "G1r_grounding_gemini_2_5_real_shape",
        "G2r_grounding_gemini_3_real_shape",
        "G3r_grounding_via_agent_tool_real_shape",
        "T1_tool_use_prompt_tokens",
    ):
        assert by_id[case_id].verdict != "PASS", case_id
    # A1 no longer separates them: the served model (gemini-3.5-flash-lite, since 2026-12-14) has one input
    # rate for text and audio, so pricing every prompt token at the text rate is now the right figure.
    assert by_id["A1_audio_input"].verdict == "PASS"
    assert by_id["C4_double_registration"].verdict == "FAIL"
    assert "2.00x" in by_id["C4_double_registration"].reason


# --- scorecard header -----------------------------------------------------------------------------


def test_the_scorecard_header_names_the_installed_google_adk_and_tool(capsys):
    assert main(["run", "--adapter", "reference"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "Scorecard: in-repo"
    adk = importlib.metadata.version("google-adk")
    genai = importlib.metadata.version("google-genai")
    assert lines[1] == (
        f"Resolved: google-adk {adk}, google-genai {genai}, python {platform.python_version()}"
    )


def test_the_json_scorecard_carries_the_resolved_versions(capsys):
    assert main(["run", "--adapter", "reference", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["tool"] == "in-repo"
    assert payload["resolved"] == {
        "google-adk": importlib.metadata.version("google-adk"),
        "google-genai": importlib.metadata.version("google-genai"),
        "python": platform.python_version(),
    }

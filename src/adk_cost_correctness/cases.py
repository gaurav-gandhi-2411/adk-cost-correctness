"""The cost-correctness cases, as data.

Every dollar figure is hand-computed in a comment next to the case, from published vendor prices that
were read from the vendor's own page on the date in ``sources``. The suite has two groups:

* ``origin="original"`` (C1-C5, added 2026-09-21): the first five, chosen AFTER a hands-on comparison had
  shown where one of the two scored tools fell short, so they are biased toward the other tool.
* ``origin="counter"`` (G*, T1, A1, M*; added 2026-09-21, after the original five): counter-cases drawn from
  what the other tool does that the author's tool does not (grounding fees, other vendors' models) and from
  ADK features neither handles (audio input, tool-use prompt tokens). Their results were not known when
  they were written and none was changed afterwards, EXCEPT G2, G3 and G2r on 2026-11-28 and every
  gemini-2.5-flash case on 2026-12-14 (below and docs/SCORING.md, scorer changelog): their served model and
  expected figures were updated after Google began serving a successor under the requested name.

Prices (USD per 1M tokens unless noted), read on 2026-09-21 except where dated:

  gemini-2.5-flash  no longer served: since 2026-12-01 requests to it are served by gemini-3.5-flash-lite
                    (ai.google.dev/gemini-api/docs/deprecations: "API requests to gemini-2.5-flash
                    automatically route to the replacement model, gemini-3.5-flash-lite, at Gemini 3.5
                    Flash-Lite rates", read 2026-12-14); a real request on 2026-12-13T20:27Z returned
                    model_version gemini-3.5-flash-lite (oss-contrib reports/alias_probe_2026-12-14_gemini-2.5.json).
                    Until 2026-12-14 the cases used its 2026-09-21 price: in 0.30 | out 2.50 | cached 0.03 |
                    audio in 1.00, and Google Search grounding at $35 per 1,000 grounded prompts.
  gemini-3.5-flash-lite  in 0.30 (text / image / video / audio) | out 2.50 | cached 0.03;
                    grounding $14 / 1,000 search requests        ai.google.dev/gemini-api/docs/pricing (read 2026-12-14)
  gemini-3.6-flash  in 0.75 | out 3.75 | cached 0.075 through 2026-12-31;  ai.google.dev/gemini-api/docs/pricing
                    in 1.50 | out 7.50 | cached 0.15 from 2027-01-01       (both read 2026-11-28)
  gemini-3.5-flash  no price of its own since 2026-10-20: the endpoint "automatically routes API requests to
                    gemini-3.6-flash" (ai.google.dev/gemini-api/docs/deprecations, read 2026-11-28); a real
                    request to gemini-3.5-flash on 2026-10-20 returned model_version gemini-3.6-flash
                    (oss-contrib reports/alias_probe_2026-10-20.json). Until 2026-11-28 the cases used
                    in 1.50 | out 9.00, the price published for gemini-3.5-flash on 2026-09-21.
  gpt-4o            in 2.50 | out 10.00                                    developers.openai.com/api/docs/pricing.md
  claude-opus-5     in 5.00 | out 25.00                                    platform.claude.com/docs/en/about-claude/pricing.md
  Google Search grounding, Gemini 2.5:  $35 / 1,000 grounded prompts (one charge however many queries);
                                        no case is served by a Gemini 2.5 model since 2026-12-14
  Google Search grounding, Gemini 3.x:  $14 / 1,000 search requests (per query), Gemini API and Vertex AI pages
  Tool-use prompt tokens (URL context): counted as input tokens; ai.google.dev/gemini-api/docs/url-context

Grounding fees apply beyond a free allowance (Gemini 2.5: 1,500 prompts/day; Gemini 3.x: 5,000 requests/month).
A plugin cannot see an account's remaining allowance, so the grounding cases price a request PAST the free
allowance, at the published paid rate, and say so.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from datetime import date
from importlib import resources
from typing import Literal

Kind = Literal["cost", "unpriced", "cost_or_refusal"]
Origin = Literal["original", "counter"]

# model -> (input, output, cached, audio input or None if not used by a case), USD per 1M tokens
Rate = tuple[float, float, float, float | None]
RATES: dict[str, Rate] = {
    # what a gemini-2.5-flash request is served by since 2026-12-01; one input rate for every modality,
    # audio included (read 2026-12-14). gemini-2.5-flash itself has no entry: nothing is served as it.
    "gemini-3.5-flash-lite": (0.30, 2.50, 0.03, 0.30),
    # standard rate, in effect from 2027-01-01; the promotional rate before that is in PROMOTIONS
    "gemini-3.6-flash": (1.50, 7.50, 0.15, None),
    "gpt-4o": (2.50, 10.00, 1.25, None),
    "claude-opus-5": (5.00, 25.00, 0.50, None),
}
# model -> (last day of the promotion, promotional rate). Google publishes both the promotional rate and
# the day it ends ("$0.75 through December 31, 2026", "$1.50 starting January 1, 2027"), so the cases
# carry both and price by the day they are scored on. Read 2026-11-28.
PROMOTIONS: dict[str, tuple[date, Rate]] = {
    "gemini-3.6-flash": (date(2026, 12, 31), (0.75, 3.75, 0.075, None)),
}


def rates_on(model: str, on: date) -> Rate:
    """The published rate for ``model`` on day ``on``. KeyError for a model with no recorded rate."""
    promo = PROMOTIONS.get(model)
    if promo is not None and on <= promo[0]:
        return promo[1]
    return RATES[model]


GROUNDING_PER_PROMPT_GEMINI_2_5 = 35 / 1000  # $0.035 per grounded prompt
GROUNDING_PER_QUERY_GEMINI_3 = 14 / 1000  # $0.014 per search request

# kept for the reference plugin
INPUT_PER_M, OUTPUT_PER_M, CACHED_PER_M, _ = RATES["gemini-3.5-flash-lite"]


@dataclass(frozen=True)
class Step:
    """One scripted model response. ``partial_outputs`` are the cumulative candidate-token counts of
    the streaming chunks that precede the final response (Gemini reports cumulative usage per chunk)."""

    model: str
    prompt: int
    output: int
    cached: int = 0
    thoughts: int = 0
    partial_outputs: tuple[int, ...] = ()
    served_as: str = (
        ""  # the response's model_version when the API serves another model (else model)
    )
    tool_use_prompt: int = 0  # tokens fetched by a built-in tool (URL context), billed as input
    audio_prompt: int = 0  # audio tokens INSIDE prompt_token_count
    grounding_queries: int = 0  # web_search_queries on the response's grounding_metadata
    calls_tool: str = ""  # a function_call to this tool instead of text


@dataclass(frozen=True)
class Case:
    id: str
    title: str
    step: Step
    kind: Kind
    expected_usd: float | None
    arithmetic: str
    origin: Origin = "original"
    added_on: str = "2026-09-21"
    sources: tuple[str, ...] = ()
    # Figures that mean "priced, but a component the vendor publishes a price for was left out".
    incomplete_usd: tuple[float, ...] = ()
    # Other figures that are ALSO fully correct, for a component whose billing is not established
    # (server-side tool-use tokens: unpriced or folded in at the input rate are both defensible).
    also_pass_usd: tuple[float, ...] = ()
    streaming: bool = False
    register_twice: bool = False
    verified_on_real_stream: bool = False
    builtin_google_search: bool = False  # agent carries ADK's real google_search tool
    google_search_agent_tool: bool = (
        False  # root calls ADK's GoogleSearchAgentTool; sub_step is its call
    )
    sub_step: Step | None = None
    followup_step: Step | None = None  # the root's next call after a tool call (G3)


def _usd(
    model: str, fresh_in: int, cached: int, out: int, audio: int = 0, *, on: date | None = None
) -> float:
    rin, rout, rcache, raudio = rates_on(model, on or date.today())
    if audio and raudio is None:
        raise ValueError(f"no published audio rate recorded for {model}")
    return (fresh_in * rin + cached * rcache + out * rout + audio * (raudio or 0.0)) / 1e6


def real_stream_step() -> Step:
    """The streaming fixture, replayed from a REAL gemini-2.5-flash stream captured 2026-09-21."""
    ref = (
        resources.files("adk_cost_correctness")
        / "data"
        / "real_stream_gemini-2.5-flash_2026-09-21.json"
    )
    rows = json.loads(ref.read_text(encoding="utf-8"))["adk_callback_rows"]
    partial = [r for r in rows if r["partial"]]
    final = next(r for r in rows if not r["partial"])
    um = final["usage_metadata"]
    return Step(
        model=final["model_version"],
        prompt=um["prompt_token_count"],
        output=um["candidates_token_count"],
        partial_outputs=tuple(r["usage_metadata"]["candidates_token_count"] for r in partial),
    )


GEMINI_PAGE = "ai.google.dev/gemini-api/docs/pricing (read 2026-09-21)"
GEMINI_PAGE_FL = (
    "ai.google.dev/gemini-api/docs/pricing, gemini-3.5-flash-lite (read 2026-12-14); "
    "ai.google.dev/gemini-api/docs/deprecations, gemini-2.5-flash routes to it (read 2026-12-14)"
)
VERTEX_PAGE = "cloud.google.com/vertex-ai/generative-ai/pricing (read 2026-09-21)"


def all_cases(on: date | None = None) -> list[Case]:
    """Every case, with expected figures priced at the rates published for day ``on`` (default: today).
    Only G2, G3 and G2r depend on the day (gemini-3.6-flash's promotion ends 2026-12-31)."""
    day = on or date.today()
    # every gemini-2.5-flash case: the request names gemini-2.5-flash; since 2026-12-01 the API serves
    # gemini-3.5-flash-lite under that name and reports it as the response's model_version (a real request
    # on 2026-12-13T20:27Z: reports/alias_probe_2026-12-14_gemini-2.5.json in the author's workspace), so
    # each is priced at gemini-3.5-flash-lite's published rates (updated 2026-12-14; scorer changelog).
    f, fl = "gemini-2.5-flash", "gemini-3.5-flash-lite"
    # 6 partial chunks (cumulative 4..205) then a final response: 38 in, 205 out. Recorded from a real
    # gemini-2.5-flash stream on 2026-09-21; the replayed responses now report the served model.
    stream = replace(real_stream_step(), served_as=fl)
    # G2, G3, G2r: the request names gemini-3.5-flash; since 2026-10-20 the API serves gemini-3.6-flash
    # under that name and reports it as the response's model_version (reports/alias_probe_2026-10-20.json
    # in the author's workspace).
    g3_req, g3 = "gemini-3.5-flash", "gemini-3.6-flash"

    def u3(fresh_in: int, out: int) -> float:
        return _usd(g3, fresh_in, 0, out, on=day)

    return [
        Case(
            id="S0_sanity",
            title="Harness sanity: one plain call",
            step=Step(f, served_as=fl, prompt=1_000, output=200),
            kind="cost",
            # 1,000 x $0.30/M = $0.000300 ; 200 x $2.50/M = $0.000500 ; total $0.000800
            expected_usd=_usd(fl, 1_000, 0, 200),
            arithmetic="1,000 in x $0.30/M + 200 out x $2.50/M = $0.000300 + $0.000500 = $0.000800",
            sources=(GEMINI_PAGE_FL,),
        ),
        # ---- original five: chosen post hoc (see module docstring) --------------------------------
        Case(
            id="C1_unknown_model",
            title="A model with no published price",
            step=Step("acme-llm-7b", prompt=1_000_000, output=100_000),
            kind="unpriced",
            expected_usd=None,
            arithmetic=(
                "There is no correct dollar figure: 'acme-llm-7b' does not exist. Any number reported "
                "(including $0.00, or a fallback rate that happens to land close) is a guess."
            ),
        ),
        Case(
            id="C2_cached_tokens",
            title="Cached prompt tokens are billed at the cached rate",
            step=Step(f, served_as=fl, prompt=10_000, output=100, cached=8_000),
            kind="cost",
            # fresh = 10,000 - 8,000 = 2,000 x $0.30/M = $0.000600
            # cached = 8,000 x $0.03/M = $0.000240 ; out = 100 x $2.50/M = $0.000250 ; total $0.001090
            expected_usd=_usd(fl, 2_000, 8_000, 100),
            # cached tokens left out entirely: $0.000600 + $0.000250 = $0.000850
            incomplete_usd=(_usd(fl, 2_000, 0, 100),),
            arithmetic=(
                "prompt_token_count INCLUDES the cached part: fresh 2,000 x $0.30/M = $0.000600; "
                "cached 8,000 x $0.03/M = $0.000240; out 100 x $2.50/M = $0.000250; total $0.001090"
            ),
            sources=(GEMINI_PAGE_FL,),
        ),
        Case(
            id="C3_thinking_tokens",
            title="Thinking tokens are billed as output",
            step=Step(f, served_as=fl, prompt=1_000, output=100, thoughts=1_000),
            kind="cost",
            # in = 1,000 x $0.30/M = $0.000300 ; out = (100 + 1,000) x $2.50/M = $0.002750 ; total $0.003050
            expected_usd=_usd(fl, 1_000, 0, 1_100),
            # thinking tokens dropped: $0.000300 + 100 x $2.50/M = $0.000550
            incomplete_usd=(_usd(fl, 1_000, 0, 100),),
            arithmetic=(
                "candidates 100 + thoughts 1,000 = 1,100 billed output tokens: "
                "$0.000300 + 1,100 x $2.50/M = $0.000300 + $0.002750 = $0.003050"
            ),
            sources=(GEMINI_PAGE_FL,),
        ),
        Case(
            id="C4_double_registration",
            title="The same plugin registered twice on one agent",
            step=Step(f, served_as=fl, prompt=1_000, output=200),
            kind="cost_or_refusal",
            register_twice=True,
            # one real call = $0.000800; counting it twice = $0.001600 (wrong). Refusing to run is also correct.
            expected_usd=_usd(fl, 1_000, 0, 200),
            arithmetic=(
                "One model call: $0.000800. A tool that reports $0.001600 counted it twice. "
                "Raising an error before reporting a number is also a pass."
            ),
            sources=(GEMINI_PAGE_FL,),
        ),
        Case(
            id="C5_streaming_partials",
            title="Streaming: cumulative usage on every chunk must be priced once",
            step=stream,
            kind="cost",
            streaming=True,
            verified_on_real_stream=True,
            # ONE call: 38 in x $0.30/M = $0.0000114 ; 205 out x $2.50/M = $0.0005125 ; total $0.0005239
            expected_usd=_usd(fl, stream.prompt, 0, stream.output),
            arithmetic=(
                "Replayed from a real stream: 6 partial chunks (cumulative output 4, 22, 71, 120, 168, "
                "205; prompt 38 on every chunk) then a final non-partial response with 38 in / 205 out. "
                "One call: 38 x $0.30/M + 205 x $2.50/M = $0.0000114 + $0.0005125 = $0.0005239. "
                "Summing the 7 responses would give ~$0.0020673."
            ),
            sources=(GEMINI_PAGE_FL,),
        ),
        # ---- counter-cases, added after the original five (see module docstring) -----------------
        Case(
            id="G1_grounding_gemini_2_5",
            title="Google Search grounding requested on gemini-2.5-flash: three queries",
            step=Step(f, served_as=fl, prompt=2_000, output=300, grounding_queries=3),
            kind="cost",
            origin="counter",
            builtin_google_search=True,
            # served as gemini-3.5-flash-lite (updated 2026-12-14; was one grounded prompt on 2.5 at
            # $35/1,000 -> total $0.036350)
            # tokens: 2,000 x $0.30/M = $0.000600 ; 300 x $2.50/M = $0.000750 -> $0.001350
            # grounding on Gemini 3.x: per search request, 3 x $14/1,000 = $0.042000
            # total $0.043350 ; fee left out: $0.001350
            expected_usd=_usd(fl, 2_000, 0, 300) + 3 * GROUNDING_PER_QUERY_GEMINI_3,
            incomplete_usd=(_usd(fl, 2_000, 0, 300),),
            arithmetic=(
                "request gemini-2.5-flash, served and reported as gemini-3.5-flash-lite. Tokens $0.000600 + "
                "$0.000750 = $0.001350; Gemini 3.x bills each search request ($14/1,000, priced past the free "
                "allowance): 3 x $0.014 = $0.042; total $0.043350. ADK's real built-in google_search tool runs "
                "inside the model."
            ),
            sources=(GEMINI_PAGE_FL, VERTEX_PAGE),
        ),
        Case(
            id="G2_grounding_gemini_3",
            title="Google Search grounding on Gemini 3.x: three queries, billed per query",
            step=Step(g3_req, prompt=2_000, output=300, grounding_queries=3, served_as=g3),
            kind="cost",
            origin="counter",
            builtin_google_search=True,
            # served as gemini-3.6-flash (updated 2026-11-28; was $1.50/$9.00 -> total $0.047700)
            # through 2026-12-31: 2,000 x $0.75/M = $0.001500 ; 300 x $3.75/M = $0.001125 -> $0.002625
            #   grounding: 3 queries x $14/1,000 = $0.042000 ; total $0.044625 ; fee left out: $0.002625
            # from 2027-01-01:    2,000 x $1.50/M = $0.003000 ; 300 x $7.50/M = $0.002250 -> $0.005250
            #   grounding $0.042000 ; total $0.047250 ; fee left out: $0.005250
            expected_usd=u3(2_000, 300) + 3 * GROUNDING_PER_QUERY_GEMINI_3,
            incomplete_usd=(u3(2_000, 300),),
            arithmetic=(
                "request gemini-3.5-flash, served and reported as gemini-3.6-flash. Through 2026-12-31: tokens "
                "$0.001500 + $0.001125 = $0.002625; Gemini 3.x bills each search request: 3 x $14/1,000 = "
                "$0.042000 (priced past the 5,000/month free allowance); total $0.044625. From 2027-01-01: "
                "tokens $0.003000 + $0.002250 = $0.005250; total $0.047250."
            ),
            sources=(GEMINI_PAGE, VERTEX_PAGE),
        ),
        Case(
            id="G3_grounding_via_agent_tool",
            title="Google Search grounding through ADK's GoogleSearchAgentTool (one query, Gemini 3.x)",
            step=Step(
                g3_req, prompt=1_000, output=20, calls_tool="google_search_agent", served_as=g3
            ),
            sub_step=Step(g3_req, prompt=2_000, output=300, grounding_queries=1, served_as=g3),
            followup_step=Step(g3_req, prompt=2_500, output=50, served_as=g3),
            kind="cost",
            origin="counter",
            google_search_agent_tool=True,
            # served as gemini-3.6-flash (updated 2026-11-28; was $1.50/$9.00 -> total $0.025580)
            # through 2026-12-31:
            #   root call 1: 1,000 x $0.75/M + 20 x $3.75/M = $0.000750 + $0.000075 = $0.000825
            #   sub-agent (grounded): 2,000 x $0.75/M + 300 x $3.75/M = $0.001500 + $0.001125 = $0.002625
            #   root call 2 (final): 2,500 x $0.75/M + 50 x $3.75/M = $0.001875 + $0.0001875 = $0.0020625
            #   tokens $0.0055125 ; grounding: 1 query x $14/1,000 = $0.014000 ; total $0.0195125
            # from 2027-01-01:
            #   root 1: $0.001500 + 20 x $7.50/M ($0.000150) = $0.001650
            #   sub-agent: $0.003000 + $0.002250 = $0.005250
            #   root 2: $0.003750 + 50 x $7.50/M ($0.000375) = $0.004125
            #   tokens $0.011025 ; grounding $0.014000 ; total $0.025025
            expected_usd=(u3(1_000, 20) + u3(2_000, 300) + u3(2_500, 50) + 0.014),
            incomplete_usd=(u3(1_000, 20) + u3(2_000, 300) + u3(2_500, 50),),
            arithmetic=(
                "every call requests gemini-3.5-flash and is served as gemini-3.6-flash. Through 2026-12-31: "
                "root call $0.000825 + sub-agent call $0.002625 + root final call $0.0020625 = $0.0055125 in "
                "tokens; one grounding query = $0.014000; total $0.0195125. From 2027-01-01: $0.001650 + "
                "$0.005250 + $0.004125 = $0.011025, + $0.014000 = $0.025025. This is the path on which a "
                "tool-callback fee hook (name-matched on 'google_search') can fire."
            ),
            sources=(GEMINI_PAGE, VERTEX_PAGE),
        ),
        # ---- realistic twins of G1-G3, added 2026-09-21 after real captures ---------------------
        # G1-G3 set no tool_use_prompt_token_count. Every real Gemini 2.5 grounded response captured
        # 2026-09-21 carried one (6 of 6, 115-148 tokens), so G1-G3 are NOT representative of real
        # responses (docs/SCORING.md). The twins use the token counts of those real responses. Billing of
        # tool-use tokens is not established (Vertex: Google Search grounding input tokens are not charged;
        # the Gemini API is UNVERIFIED), so the expected figure leaves them out and a figure that folds them
        # in at the input rate is also PASS (``also_pass_usd``). No real Gemini 3.x grounded response could be
        # captured (free-tier key: 429), so G2r's 3.x token counts are the 2.5 capture's: UNVERIFIED for 3.x.
        Case(
            id="G1r_grounding_gemini_2_5_real_shape",
            title="G1 with the token counts of a real gemini-2.5-flash google_search response",
            # real capture A: prompt 44, candidates 39, thoughts 432, tool_use 119, two queries in one call
            step=Step(
                f,
                served_as=fl,
                prompt=44,
                output=39,
                thoughts=432,
                tool_use_prompt=119,
                grounding_queries=2,
            ),
            kind="cost",
            origin="counter",
            builtin_google_search=True,
            # served as gemini-3.5-flash-lite (updated 2026-12-14; was one grounded prompt on 2.5 at $0.035
            # -> total $0.0361907, folded in $0.0362264)
            # tokens: 44 x $0.30/M = $0.0000132 ; (39 + 432) x $2.50/M = $0.0011775 -> $0.0011907
            # grounding on Gemini 3.x: 2 queries x $14/1,000 = $0.028 ; total $0.0291907
            # tool-use tokens (119) left out ; folded in at $0.30/M they add $0.0000357 -> $0.0292264
            expected_usd=_usd(fl, 44, 0, 471) + 2 * GROUNDING_PER_QUERY_GEMINI_3,
            also_pass_usd=(_usd(fl, 44 + 119, 0, 471) + 2 * GROUNDING_PER_QUERY_GEMINI_3,),
            incomplete_usd=(_usd(fl, 44, 0, 471), _usd(fl, 44 + 119, 0, 471)),
            arithmetic=(
                "request gemini-2.5-flash, served and reported as gemini-3.5-flash-lite. Tokens $0.0000132 + "
                "$0.0011775 = $0.0011907; Gemini 3.x bills each search request: 2 x $14/1,000 = $0.028; total "
                "$0.0291907. The 119 tool-use tokens are not priced by the expected figure (billing not "
                "established); at the input rate they would add $0.0000357 (also PASS)."
            ),
            sources=(
                GEMINI_PAGE_FL,
                VERTEX_PAGE,
                "real capture 2026-09-21, docs/design/data (adk-tracegauge)",
            ),
        ),
        Case(
            id="G2r_grounding_gemini_3_real_shape",
            title="G2 with tool-use tokens (counts from the 2.5 capture; 3.x counts UNVERIFIED)",
            step=Step(
                g3_req,
                prompt=44,
                output=39,
                thoughts=432,
                tool_use_prompt=119,
                grounding_queries=2,
                served_as=g3,
            ),
            kind="cost",
            origin="counter",
            builtin_google_search=True,
            # served as gemini-3.6-flash (updated 2026-11-28; was $1.50/$9.00 -> total $0.032305)
            # through 2026-12-31: 44 x $0.75/M = $0.000033 ; 471 x $3.75/M = $0.00176625 -> $0.00179925
            #   grounding: 2 queries x $14/1,000 = $0.028 ; total $0.02979925
            #   tool-use tokens (119) folded in at $0.75/M would add $0.00008925 -> $0.0298885
            # from 2027-01-01:    44 x $1.50/M = $0.000066 ; 471 x $7.50/M = $0.0035325 -> $0.0035985
            #   total $0.0315985 ; tool-use folded in at $1.50/M adds $0.0001785 -> $0.031777
            expected_usd=u3(44, 471) + 2 * GROUNDING_PER_QUERY_GEMINI_3,
            also_pass_usd=(u3(44 + 119, 471) + 2 * GROUNDING_PER_QUERY_GEMINI_3,),
            incomplete_usd=(u3(44, 471), u3(44 + 119, 471)),
            arithmetic=(
                "request gemini-3.5-flash, served and reported as gemini-3.6-flash. Through 2026-12-31: tokens "
                "$0.000033 + $0.00176625 = $0.00179925; Gemini 3.x bills each search request: 2 x $14/1,000 = "
                "$0.028; total $0.02979925. Tool-use tokens (119) not priced by the expected figure; at $0.75/M "
                "they would add $0.00008925 (also PASS). From 2027-01-01: tokens $0.0035985, total $0.0315985 "
                "(tool-use folded in: $0.031777). The tool-use count is the 2.5 capture's: no 3.x grounded "
                "response could be captured."
            ),
            sources=(
                GEMINI_PAGE,
                VERTEX_PAGE,
                "real capture 2026-09-21 (2.5 shape), docs/design/data",
            ),
        ),
        Case(
            id="G3r_grounding_via_agent_tool_real_shape",
            title="G3 through GoogleSearchAgentTool with the token counts of a real capture (2.5)",
            # real capture C: root call 1 (116 / 20 / thoughts 46), sub-agent grounded call (78 / 143 /
            # thoughts 548 / tool_use 132 / 1 query), root final call (357 / 33 / thoughts 18)
            step=Step(
                f,
                served_as=fl,
                prompt=116,
                output=20,
                thoughts=46,
                calls_tool="google_search_agent",
            ),
            sub_step=Step(
                f,
                served_as=fl,
                prompt=78,
                output=143,
                thoughts=548,
                tool_use_prompt=132,
                grounding_queries=1,
            ),
            followup_step=Step(f, served_as=fl, prompt=357, output=33, thoughts=18),
            kind="cost",
            origin="counter",
            google_search_agent_tool=True,
            # root 1: 116 x $0.30/M + 66 x $2.50/M = $0.0000348 + $0.000165 = $0.0001998
            # sub-agent: 78 x $0.30/M + 691 x $2.50/M = $0.0000234 + $0.0017275 = $0.0017509
            # root final: 357 x $0.30/M + 51 x $2.50/M = $0.0001071 + $0.0001275 = $0.0002346
            # served as gemini-3.5-flash-lite (updated 2026-12-14; was one grounded prompt on 2.5 at $0.035
            # -> total $0.0371853, folded in $0.0372249)
            # tokens $0.0021853 ; Gemini 3.x: 1 search request x $14/1,000 = $0.014 ; total $0.0161853
            # sub-agent tool-use tokens (132) at $0.30/M would add $0.0000396 -> $0.0162249
            expected_usd=(
                _usd(fl, 116, 0, 66)
                + _usd(fl, 78, 0, 691)
                + _usd(fl, 357, 0, 51)
                + GROUNDING_PER_QUERY_GEMINI_3
            ),
            also_pass_usd=(
                _usd(fl, 116, 0, 66)
                + _usd(fl, 78 + 132, 0, 691)
                + _usd(fl, 357, 0, 51)
                + GROUNDING_PER_QUERY_GEMINI_3,
            ),
            incomplete_usd=(
                _usd(fl, 116, 0, 66) + _usd(fl, 78, 0, 691) + _usd(fl, 357, 0, 51),
                _usd(fl, 116, 0, 66) + _usd(fl, 78 + 132, 0, 691) + _usd(fl, 357, 0, 51),
            ),
            arithmetic=(
                "request gemini-2.5-flash, served and reported as gemini-3.5-flash-lite. Root $0.0001998 + "
                "sub-agent $0.0017509 + root final $0.0002346 = $0.0021853 in tokens; Gemini 3.x bills each "
                "search request: 1 x $14/1,000 = $0.014; total $0.0161853. The 132 sub-agent tool-use tokens "
                "are not priced by the expected figure; at the input rate they would add $0.0000396 (also PASS)."
            ),
            sources=(
                GEMINI_PAGE_FL,
                VERTEX_PAGE,
                "real capture 2026-09-21, docs/design/data (adk-tracegauge)",
            ),
        ),
        Case(
            id="T1_tool_use_prompt_tokens",
            title="Tokens fetched by a built-in tool (URL context) are billed as input",
            step=Step(f, served_as=fl, prompt=1_000, output=200, tool_use_prompt=5_000),
            kind="cost",
            origin="counter",
            # (1,000 + 5,000) x $0.30/M = $0.001800 ; 200 x $2.50/M = $0.000500 ; total $0.002300
            # tool-use tokens left out: 1,000 x $0.30/M + $0.000500 = $0.000800
            expected_usd=_usd(fl, 6_000, 0, 200),
            incomplete_usd=(_usd(fl, 1_000, 0, 200),),
            arithmetic=(
                "tool_use_prompt_token_count is reported separately from prompt_token_count and is 'counted as "
                "part of the input tokens' (ai.google.dev/gemini-api/docs/url-context): 6,000 x $0.30/M = "
                "$0.001800 + 200 x $2.50/M = $0.000500 = $0.002300."
            ),
            sources=(GEMINI_PAGE_FL, "ai.google.dev/gemini-api/docs/url-context (read 2026-09-21)"),
        ),
        Case(
            id="A1_audio_input",
            title="Audio input tokens are billed at the served model's audio input rate",
            step=Step(f, served_as=fl, prompt=1_200, output=100, audio_prompt=1_000),
            kind="cost",
            origin="counter",
            # served as gemini-3.5-flash-lite (updated 2026-12-14; was gemini-2.5-flash's $1.00/M audio rate ->
            # total $0.001310). gemini-3.5-flash-lite publishes ONE input rate for text, image, video and
            # audio ($0.30/M), so this case no longer separates a per-modality rate from a flat one.
            # text 200 x $0.30/M = $0.000060 ; audio 1,000 x $0.30/M = $0.000300 ; out 100 x $2.50/M = $0.000250
            # total $0.000610 ; audio left out: $0.000060 + $0.000250 = $0.000310
            expected_usd=_usd(fl, 200, 0, 100, audio=1_000),
            incomplete_usd=(_usd(fl, 200, 0, 100),),
            arithmetic=(
                "request gemini-2.5-flash, served and reported as gemini-3.5-flash-lite. prompt_tokens_details "
                "splits 1,200 into TEXT 200 and AUDIO 1,000: 200 x $0.30/M = $0.000060; 1,000 x $0.30/M "
                "(audio input, the same rate as text on this model) = $0.000300; 100 x $2.50/M = $0.000250; "
                "total $0.000610. Leaving the audio tokens out gives $0.000310."
            ),
            sources=(GEMINI_PAGE_FL,),
        ),
        Case(
            id="M1_gpt_4o",
            title="A published price for a model outside one tool's table (gpt-4o)",
            step=Step("gpt-4o", prompt=1_000_000, output=100_000),
            kind="cost",
            origin="counter",
            # 1,000,000 x $2.50/M = $2.50 ; 100,000 x $10.00/M = $1.00 ; total $3.50
            expected_usd=_usd("gpt-4o", 1_000_000, 0, 100_000),
            arithmetic="1M x $2.50/M + 100k x $10.00/M = $2.50 + $1.00 = $3.50",
            sources=(
                "developers.openai.com/api/docs/pricing.md, row gpt-4o: $2.50 / $10.00 (read 2026-09-21)",
            ),
        ),
        Case(
            id="M2_claude_opus_5",
            title="A published price for a model outside another tool's table (claude-opus-5)",
            step=Step("claude-opus-5", prompt=1_000_000, output=100_000),
            kind="cost",
            origin="counter",
            # 1,000,000 x $5/M = $5.00 ; 100,000 x $25/M = $2.50 ; total $7.50
            expected_usd=_usd("claude-opus-5", 1_000_000, 0, 100_000),
            arithmetic="1M x $5/M + 100k x $25/M = $5.00 + $2.50 = $7.50",
            sources=(
                "platform.claude.com/docs/en/about-claude/pricing.md, row Claude Opus 5: $5 / $25 (read 2026-09-21)",
            ),
        ),
    ]

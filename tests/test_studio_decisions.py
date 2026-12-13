"""Regression probes for the comparative decision and native routing."""

import json
from unittest.mock import AsyncMock

import pytest

from frontend_design_loop_core import mcp_code_server as server
from frontend_design_loop_core.config import load_config
from frontend_design_loop_core.evidence import visual_verdict
from frontend_design_loop_core.providers import NativeCLIError, ProviderFactory


def report(label, score=9.8):
    return dict(
        schema_version=1,
        status="assessed",
        broken=False,
        score=score,
        blockers=[],
        uncertainty=[],
        limits=[],
        baseline_comparison=label,
        gain=dict(
            candidate_image=0,
            baseline_image=1,
            change="Selected glaze stays visible",
            effect="The collector can check the total before adding",
        ),
        evidence=dict(kind="ui", sufficient=True, observations=["Price next to glaze"]),
        **{"pass": None},
    )


def shot(index, image):
    return dict(
        label="phone", width=375, height=812, state="initial", image_index=index, sha256=image
    )


@pytest.mark.parametrize(
    "label", ["same", "mixed", "uncertain", "worse", "no_baseline", "BETTER", None]
)
def test_high_rating_cannot_rescue_an_unproven_gain(label):
    from frontend_design_loop_core.studio import compare

    r = report(label)
    compare(r, [shot(0, "a")], [shot(1, "b")])
    assert not visual_verdict(r, 8)[0] and r["blockers"]


def test_identical_images_missing_observation_and_mismatched_states_cannot_win():
    from frontend_design_loop_core.studio import compare

    for original in [
        shot(1, "a"),
        dict(shot(1, "b"), state="open"),
        dict(shot(1, "b"), width=1440),
    ]:
        r = report("better")
        compare(r, [shot(0, "a")], [original])
        assert not visual_verdict(r, 8)[0]
    for key, bad in [
        ("candidate_image", False),
        ("baseline_image", 4),
        ("change", ""),
        ("effect", {}),
    ]:
        r = report("better")
        r["gain"][key] = bad
        compare(r, [shot(0, "a")], [shot(1, "b")])
        assert not visual_verdict(r, 8)[0]


def test_supported_gain_remains_subject_to_functional_checks():
    from frontend_design_loop_core.studio import compare

    r = report("better", 8.3)
    compare(r, [shot(0, "a")], [shot(1, "b")])
    assert visual_verdict(r, 8)[0]
    r["blockers"].append("failed keyboard check")
    assert not visual_verdict(r, 8)[0]


async def test_redesign_defaults_and_explicit_limits(monkeypatch):
    solve = AsyncMock(return_value={})
    monkeypatch.setattr(server, "frontend_design_loop_solve", solve)
    opts = dict(
        repo_path=".",
        model="demo",
        goal="Tell the story",
        preview_command=["test"],
        preview_url="http://127.0.0.1:{port}",
        design_scope="redesign",
    )
    await server.frontend_design_loop_design(**opts)
    assert solve.call_args.kwargs["planning_mode"] == "design"
    assert solve.call_args.kwargs["max_candidates"] == 2
    assert solve.call_args.kwargs["native_edit_timeout_s"] == 600
    assert solve.call_args.kwargs["max_vision_fix_rounds"] == 2
    await server.frontend_design_loop_design(
        **opts,
        max_candidates=1,
        planning_mode="off",
        max_vision_fix_rounds=0,
        native_edit_timeout_s=1200,
    )
    assert solve.call_args.kwargs["planning_mode"] == "off"
    assert solve.call_args.kwargs["max_candidates"] == 1
    assert solve.call_args.kwargs["native_edit_timeout_s"] == 1200
    assert solve.call_args.kwargs["max_vision_fix_rounds"] == 0


async def test_neon_route_fails_closed_and_sends_no_api_environment(monkeypatch, tmp_path):
    a = ProviderFactory.get("agy_cli", load_config())
    monkeypatch.setenv("GOOGLE_API_KEY", "example")
    with pytest.raises(NativeCLIError):
        await a.preflight("gemini-4-neon-xhigh", auth_mode="subscription")
    with pytest.raises(NativeCLIError):
        await a.preflight("gemini-4-neon-high", auth_mode="configured", reasoning_profile="xhigh")
    assert "GOOGLE_API_KEY" not in a._build_env({})
    assert not a.supports_repository_edit
    opts = {"operation": "vision", "runtime_dir": tmp_path, "reasoning_profile": "xhigh"}
    args = a._build_command(model="gemini-4-neon-xhigh", prompt="sample", cwd=tmp_path, kwargs=opts)
    assert "--sandbox" in args and "--yolo" not in args and "sample" not in args
    assert (tmp_path / "task.md").read_text() == "sample"
    for bad in ["bad", json.dumps({"status": "ERROR", "response": "ok"})]:
        with pytest.raises(NativeCLIError):
            a._extract_content(stdout_text=bad, stderr_text="", output_file=None)


def test_fable52_supported_without_guessing_unlisted_versions():
    from frontend_design_loop_core.providers.claude_cli import _MODEL_EFFORTS

    assert "xhigh" in _MODEL_EFFORTS["claude-fable-5-2"]
    assert "claude-fable-5-3" not in _MODEL_EFFORTS


async def test_anonymous_voting_requires_a_reason_and_maps_the_winner(tmp_path):
    from frontend_design_loop_core.providers import CompletionResponse
    from frontend_design_loop_core.studio import faceoff

    left = tmp_path / "designer-one" / "phone.png"
    right = tmp_path / "designer-two" / "phone.png"
    for i, f in enumerate((left, right)):
        f.parent.mkdir()
        f.write_bytes(bytes([1 + i]))

    class Judge:
        choice = "B"

        async def complete_with_vision(self, **kw):
            data = kw["messages"][1].content
            assert "designer-one" not in data and "designer-two" not in data
            assert "score" not in data and len(kw["images"]) == 2
            return CompletionResponse(
                content=json.dumps(
                    dict(choice=self.choice, case_a="a", case_b="b", reason="Phone label readable")
                ),
                model="fixture",
            )

    judge = Judge()
    result = await faceoff(judge, "fixture", "Clarity", [left], [right])
    assert result["winner"] == result["order"][1]
    judge.choice = "uncertain"
    assert (await faceoff(judge, "fixture", "Clarity", [left], [right]))["winner"] is None
    judge.choice = "numerical"
    with pytest.raises(ValueError, match="Incomplete"):
        await faceoff(judge, "fixture", "Clarity", [left], [right])


def test_directions_do_not_collapse_and_user_intent_wins():
    from frontend_design_loop_core.studio import direction

    assert len({direction(n, "redesign", None, None) for n in range(8)}) == 8
    assert (
        direction(0, "redesign", ["Keep it precise"], {"directions": [{"premise": "test"}]})
        == "Keep it precise"
    )
    assert "second" in direction(1, "redesign", None, {"directions": [{}, {"premise": "second"}]})


async def test_design_planner_sees_the_actual_baseline(tmp_path, monkeypatch):
    from frontend_design_loop_core.execution_context import baseline_images
    from frontend_design_loop_core.providers import CompletionResponse

    path = tmp_path / "phone.png"
    path.write_bytes(b"before")

    class Planner:
        supports_vision = True

        async def complete_with_vision(self, **kwargs):
            assert kwargs["images"] == [b"before"]
            assert "BASELINE IMAGE MANIFEST" in kwargs["messages"][1].content
            return CompletionResponse(content="{}", model="fixture")

    monkeypatch.setattr(server.ProviderFactory, "get", lambda *a: Planner())
    token = baseline_images.set([path])
    try:
        await server._call_llm_json(
            provider_name="codex_cli",
            model="fixture",
            system_prompt="plan",
            user_prompt="Where to start?",
            temperature=0,
            max_tokens=80,
            prompt_role="planner_design",
        )
    finally:
        baseline_images.reset(token)


def test_each_builder_receives_only_its_premise_and_scope():
    from frontend_design_loop_core.studio import commission, direction, shared_plan

    plan = {"preserve": ["facts"], "directions": [{"premise": "AAA"}, {"premise": "BBB"}]}
    context = shared_plan(plan)
    assert context == {"preserve": ["facts"]} and len(plan["directions"]) == 2
    doc = commission("redesign", direction(1, "redesign", [], plan), [])
    assert "BBB" in doc and "AAA" not in doc
    repair = commission("repair", direction(0, "repair", [], {}), [])
    assert "Recompose" not in repair and "preserve" in repair


async def test_vote_does_not_forward_arbitrary_capture_metadata():
    from frontend_design_loop_core.providers import CompletionResponse
    from frontend_design_loop_core.studio import judge_options

    class Reviewer:
        async def complete_with_vision(self, **kw):
            text = kw["messages"][1].content
            assert "private" not in text
            assert text.count('"pair": 0') == 2
            return CompletionResponse(
                content=json.dumps(
                    dict(choice="tie", case_a="clear", case_b="clear", reason="Both clear")
                ),
                model="fixture",
            )

    images = {
        k: [dict(shot(i, "private"), label="private", path="private", author="private")]
        for i, k in enumerate("AB")
    }
    result = await judge_options(Reviewer(), "demo", "Try both", images, [b"a", b"b"], [0, 1], {})
    assert result["winner"] is None and result["vote"]["choice"] == "tie"


def test_supplementary_long_page_crop_is_not_a_required_state():
    from frontend_design_loop_core.studio import comparable, same_captures

    a = shot(0, "a")
    crop = dict(shot(2, "crop"), state="initial_viewport")
    b = shot(1, "b")
    after = dict(shot(3, "after"), state="after_interactions")
    assert comparable([a, crop], [b])
    assert not comparable([a, after], [b, crop])
    assert not comparable([crop], [crop])
    assert same_captures([a, after], [after, a, crop])
    assert not same_captures([a, after], [b, after])

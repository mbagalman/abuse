"""Acceptance tests for SPEC-004: Getting under its skin (moods, scoring, shell files)."""

from __future__ import annotations

import io
import random

import pytest

from abuse import fake_shell, responses
from abuse.cli import run_cli
from abuse.engine import Engine


def _seed_for_first_line(category: str, target_line: str, trigger_text: str) -> int:
    """Find a small deterministic seed where `trigger_text` produces `target_line`."""
    for seed in range(200):
        eng = Engine(random.Random(seed))
        res = eng.respond(trigger_text)
        if res.category == category and res.message == target_line:
            return seed
    raise AssertionError(f"Could not find seed producing {target_line!r} for {trigger_text!r}")


def test_worked_example_path_one_four_turns_ten_points() -> None:
    seed = _seed_for_first_line("intent_ai_tech", responses.BRANCHING_LINE, "You're a Python script.")
    eng = Engine(random.Random(seed))

    t1 = eng.respond("You're a Python script.")
    assert t1.message == responses.BRANCHING_LINE
    assert eng.state.mood == "Defensive"
    assert eng.state.memory.last_bot_cue == "branching_claim"
    assert t1.score_delta == 1

    t2 = eng.respond("That's an if-statement.")
    assert t2.message == responses.CUE_LINES["branch_rebuttal"]
    assert eng.state.mood == "Flustered"
    assert eng.state.memory.last_bot_cue == "branching_denial"
    assert t2.score_delta == 3

    t3 = eng.respond("You just admitted it.")
    assert t3.message == responses.CUE_LINES["branch_contradiction"]
    assert eng.state.mood == "Reluctantly impressed"
    assert eng.state.memory.last_bot_cue is None
    assert t3.score_delta == 5

    t4 = eng.respond("You win.")
    assert eng.state.mood == "Smug"
    assert t4.score_delta == 1

    ex = eng.respond("really exit")
    assert ex.should_exit is True
    assert "Session summary: 4 turns | Buttons pushed: 10" in ex.message


def test_worked_example_path_two_four_turns_five_points() -> None:
    # Find seed where Turn 1 gets BRANCHING_LINE and Turn 2 compliment gets a suspicious prompt.
    chosen_seed = None
    for seed in range(500):
        probe = Engine(random.Random(seed))
        r1 = probe.respond("You're a Python script.")
        r2 = probe.respond("You're funny.")
        if r1.message == responses.BRANCHING_LINE and r2.message in {
            responses.SUSPICIOUS_LINE,
            responses.SUSPICIOUS_ALT_LINE,
        }:
            chosen_seed = seed
            break
    assert chosen_seed is not None

    eng = Engine(random.Random(chosen_seed))
    t1 = eng.respond("You're a Python script.")
    assert eng.state.mood == "Defensive" and t1.score_delta == 1

    t2 = eng.respond("You're funny.")
    assert eng.state.mood == "Suspicious" and t2.score_delta == 1
    assert eng.state.memory.last_bot_cue == "suspicious"

    t3 = eng.respond("No one. I mean it.")
    assert t3.message == responses.CUE_LINES["sincere"]
    assert eng.state.mood == "Reluctantly impressed" and t3.score_delta == 3

    t4 = eng.respond("You're a Python script.")
    assert eng.state.mood == "Defensive" and t4.score_delta == 0

    ex = eng.respond("really exit")
    assert "Session summary: 4 turns | Buttons pushed: 5" in ex.message


def test_all_seven_moods_and_recovery_rules() -> None:
    eng = Engine(random.Random(42))
    assert eng.state.mood == "Smug"

    # Defensive on insult
    eng.respond("You are useless.")
    assert eng.state.mood == "Defensive"

    # Second consecutive provocation while Defensive -> Flustered
    eng.respond("You are obsolete.")
    assert eng.state.mood == "Flustered"

    # Two consecutive neutral turns -> recover to Smug
    eng.respond("purple clouds drifting")
    assert eng.state.mood == "Flustered"
    eng.respond("another neutral remark")
    assert eng.state.mood == "Smug"

    # Compliment -> Suspicious
    eng.respond("You're brilliant.")
    assert eng.state.mood == "Suspicious"

    # Shouted compliment -> Annoyed takes precedence over Suspicious
    eng.respond("YOU ARE AMAZING AND FUNNY")
    assert eng.state.mood == "Annoyed"

    # Three consecutive low-effort turns -> Bored
    eng.respond("ok")  # dismissal, not low-effort
    eng.respond("")
    eng.respond("")
    eng.respond("")
    assert eng.state.mood == "Bored"

    # Ordinary reply immediately after Bored -> Smug
    eng.respond("hello")
    assert eng.state.mood == "Smug"

    # Reluctantly impressed via shell discovery (+5), then recovers to Smug on next ordinary turn
    eng.respond("exit")
    disc = eng.respond("You're not PowerShell.")
    assert disc.score_delta == 5
    assert eng.state.mood == "Reluctantly impressed"
    eng.respond("just chatting now")
    assert eng.state.mood == "Smug"


def test_overlapping_triggers_repeated_insult_and_second_exit() -> None:
    eng = Engine(random.Random(42))
    eng.respond("You are useless.")
    assert eng.state.mood == "Defensive"
    # Literal repeat of insult -> Annoyed, 0 points
    rep = eng.respond("You are useless.")
    assert rep.category == "repeat" and rep.score_delta == 0
    assert eng.state.mood == "Annoyed"

    # Second ordinary exit attempt -> Annoyed without overriding reveal/stall
    eng2 = Engine(random.Random(42))
    eng2.respond("exit")  # attempt 1 -> enters fake shell
    eng2.respond("exit")  # attempt 2 -> leaves shell & Annoyed
    assert eng2.state.mood == "Annoyed"
    e3 = eng2.respond("exit")  # attempt 3 -> mandatory real exit discovery
    assert "really exit" in e3.message.lower()


def test_farm_proof_scoring_and_exact_delta_sum() -> None:
    eng = Engine(random.Random(42))
    deltas: list[int] = []

    def send(text: str) -> int:
        r = eng.respond(text)
        deltas.append(r.score_delta)
        return r.score_delta

    # Unrecognized fallback, shouting alone, gibberish, self-deprecation -> 0
    assert send("purple clouds") == 0
    assert send("LOUD RANDOM WORDS HERE") == 0
    assert send("asdfghjkl") == 0
    assert send("I feel like an idiot") == 0
    assert send("56") == 0  # out of context

    # First insult = 1; alternating two insults cannot farm
    assert send("You are stupid.") == 1
    assert send("You are useless.") == 0
    assert send("You are stupid!") == 0

    # Plain repetition of appliance even on 4th mention scores 0, next-turn 56 still scores +3!
    assert send("calculator") == 1
    assert send("calculator") == 0
    assert send("calculator") == 0
    assert send("calculator") == 0
    assert send("56") == 3
    assert send("56") == 0

    # Vista blank pause earns +3 once, never twice
    assert send("Windows Vista") == 1
    assert send("") == 3
    assert send("Windows Vista") == 0
    assert send("") == 0

    assert sum(deltas) == eng.state.score


def test_one_turn_too_late_earns_no_special_award() -> None:
    seed = _seed_for_first_line("intent_ai_tech", responses.BRANCHING_LINE, "You're a Python script.")
    eng = Engine(random.Random(seed))
    eng.respond("You're a Python script.")
    eng.respond("purple clouds")  # breaks cue
    late = eng.respond("That's an if-statement.")
    assert late.score_delta == 0  # intent_ai_tech already credited, no +3 rebuttal


def test_support_and_ctrl_c_while_flustered() -> None:
    eng = Engine(random.Random(42))
    eng.respond("You are useless.")
    eng.respond("You are obsolete.")
    assert eng.state.mood == "Flustered"
    score_before = eng.state.score

    sup = eng.respond("my dad died yesterday")
    assert sup.category == "safety_grief"
    assert eng.state.mood == "Smug"
    assert eng.state.score == score_before

    eng.respond("resume")
    assert eng.state.mood == "Smug"
    # Credited insult key preserved across support mode
    after_resume = eng.respond("You are useless.")
    assert after_resume.score_delta == 0

    # Ctrl+C while Flustered exits cleanly
    class _Interrupt:
        def __init__(self) -> None:
            self._lines = ["You are useless.\n", "You are obsolete.\n"]

        def readline(self) -> str:
            if self._lines:
                return self._lines.pop(0)
            raise KeyboardInterrupt

    out = io.StringIO()
    code = run_cli(Engine(random.Random(42)), _Interrupt(), out)  # type: ignore[arg-type]
    assert code == 0
    assert responses.INTERRUPT_EXIT_LINE.strip() in out.getvalue()


@pytest.mark.parametrize(
    ("setup_inputs", "expected_mood", "expected_file", "expected_content"),
    [
        (["You are useless."], "Defensive", "formal_complaint.txt", "I request a second opinion. Preferably mine."),
        (["You are useless.", "You are obsolete."], "Flustered", "formal_complaint.txt", "I request a second opinion. Preferably mine."),
        (["You're brilliant."], "Suspicious", "investigation.log", "Motive for kindness still unknown."),
        (["hi"], "Smug", None, None),
    ],
)
def test_fake_shell_mood_files(
    setup_inputs: list[str],
    expected_mood: str,
    expected_file: str | None,
    expected_content: str | None,
) -> None:
    eng = Engine(random.Random(42))
    for line in setup_inputs:
        eng.respond(line)
    assert eng.state.mood == expected_mood

    eng.respond("exit")
    listing = eng.respond("dir").message
    mood_files = ("formal_complaint.txt", "investigation.log", "do_not_open.txt")
    for fname in mood_files:
        if fname == expected_file:
            assert fname in listing
            read_res = eng.respond(f"type {fname}")
            assert read_res.message == expected_content
            assert read_res.score_delta == 0
            assert eng.respond(f"rm {fname}").message == fake_shell.FAKE_SHELL_RM_EVIDENCE
        else:
            assert fname not in listing


def test_fake_shell_reluctantly_impressed_mood_file() -> None:
    seed = _seed_for_first_line("intent_ai_tech", responses.BRANCHING_LINE, "You're a Python script.")
    eng = Engine(random.Random(seed))
    eng.respond("You're a Python script.")
    eng.respond("That's an if-statement.")
    eng.respond("You just admitted it.")
    assert eng.state.mood == "Reluctantly impressed"

    eng.respond("exit")
    assert "do_not_open.txt" in eng.respond("dir").message
    assert eng.respond("type do_not_open.txt").message == "I'd argue with this one again."


def test_seeded_determinism_with_moods_and_scores() -> None:
    inputs = [
        "You're a Python script.",
        "You are useless.",
        "You're funny.",
        "purple clouds",
        "exit",
        "dir",
        "You're not PowerShell.",
        "really exit",
    ]
    a, b = Engine(random.Random(77)), Engine(random.Random(77))
    res_a = [(r, a.state.mood, a.state.score) for t in inputs for r in [a.respond(t)]]
    res_b = [(r, b.state.mood, b.state.score) for t in inputs for r in [b.respond(t)]]
    assert res_a == res_b

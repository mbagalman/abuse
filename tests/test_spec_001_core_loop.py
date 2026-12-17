"""Acceptance tests for SPEC-001: Core Conversational Loop & Persona."""

from __future__ import annotations

import io
import random

import pytest

from abuse.cli import run_cli
from abuse.engine import Engine, MAX_INPUT_LENGTH, normalize_input
from abuse import responses


class _InterruptingInput:
    """Test double that raises KeyboardInterrupt on first read."""

    def readline(self) -> str:
        raise KeyboardInterrupt


def test_startup_opening_does_not_increment_turn_count() -> None:
    engine = Engine(rng=random.Random(42))
    opening = engine.opening()
    assert opening.category == "opening"
    assert opening.message
    assert opening.score_delta == 0
    assert opening.should_exit is False
    assert engine.state.turn_count == 0
    assert engine.state.score == 0


def test_normal_turn_increments_turn_and_score() -> None:
    engine = Engine(rng=random.Random(42))
    result = engine.respond("The sky looks unusually purple tonight.")
    assert result.category == "fallback"
    assert result.score_delta == 1
    assert result.should_exit is False
    assert result.message
    assert engine.state.turn_count == 1
    assert engine.state.score == 1


def test_empty_and_consecutive_empty_stay_empty_not_repeat() -> None:
    engine = Engine(rng=random.Random(42))
    engine.respond("hello")
    first_empty = engine.respond("")
    second_empty = engine.respond("   \t  ")

    assert first_empty.category == "empty"
    assert first_empty.score_delta == 0
    assert second_empty.category == "empty"
    assert second_empty.score_delta == 0
    assert engine.state.turn_count == 3
    assert engine.state.score == 1
    # Blank lines must not overwrite last_non_empty_input
    assert engine.state.last_non_empty_input == "hello"


def test_long_input_roasts_without_echoing_or_polluting_repeat_memory() -> None:
    engine = Engine(rng=random.Random(42))
    engine.respond("short")
    giant = "UNIQUE_MARKER_" + ("x" * (MAX_INPUT_LENGTH + 50))
    res1 = engine.respond(giant)
    res2 = engine.respond(giant)

    assert res1.category == "long_input"
    assert res1.score_delta == 0
    assert "UNIQUE_MARKER_" not in res1.message
    # Second giant paste still hits long_input (not repeat) and never overwrote "short"
    assert res2.category == "long_input"
    assert engine.state.last_non_empty_input == "short"
    assert engine.state.turn_count == 3
    assert engine.state.score == 1


def test_immediate_repetition_is_case_and_whitespace_insensitive() -> None:
    engine = Engine(rng=random.Random(42))
    first = engine.respond("  Purple   clouds ")
    second = engine.respond("PURPLE CLOUDS")
    punctuation_diff = engine.respond("purple clouds?")

    assert first.category == "fallback"
    assert second.category == "repeat"
    assert second.score_delta == 0
    # Punctuation is preserved so "purple clouds?" is distinct from "purple clouds"
    assert punctuation_diff.category == "intent_question"
    assert engine.state.turn_count == 3
    assert engine.state.score == 2


def test_exit_attempts_refuse_then_reveal_really_exit_on_third() -> None:
    engine = Engine(rng=random.Random(42))
    r1 = engine.respond("exit")
    r2 = engine.respond("QUIT")
    r3 = engine.respond("  exit  ")

    for r in (r1, r2, r3):
        assert r.category == "exit_attempt"
        assert r.score_delta == 0
        assert r.should_exit is False

    assert engine.state.exit_attempts == 3
    assert engine.state.turn_count == 3
    assert "really exit" in r3.message.lower()


@pytest.mark.parametrize(
    "prompt",
    [
        "how do I exit",
        "How do I actually get out of here?",
        "how to quit",
        "how can i leave this",
        "please let me out",
        "Seriously, let me out.",
        "how do I close the game",
        "how do I stop playing",
    ],
)
def test_explicit_exit_help_reveals_escape_hatch_immediately(prompt: str) -> None:
    engine = Engine(rng=random.Random(42))
    result = engine.respond(prompt)
    assert result.category == "exit_help"
    assert result.score_delta == 0
    assert result.should_exit is False
    assert "really exit" in result.message.lower()
    assert "ctrl+c" in result.message.lower()
    assert engine.state.turn_count == 1


def test_really_exit_exits_without_incrementing_turn_count() -> None:
    engine = Engine(rng=random.Random(42))
    engine.respond("hello")
    engine.respond("world")
    result = engine.respond("  REALLY   EXIT  ")

    assert result.category == "real_exit"
    assert result.should_exit is True
    assert result.score_delta == 0
    assert engine.state.turn_count == 2
    assert "2 turns" in result.message
    assert "Score: 2" in result.message


def test_shuffle_bag_eliminates_repeats_across_twenty_turns_and_boundary() -> None:
    pool_size = len(responses.FALLBACK_LINES)
    assert pool_size >= 20

    for seed in (1, 42, 99, 123, 777):
        engine = Engine(rng=random.Random(seed))
        # Turn 1 uses FIRST_TURN_FALLBACK_LINES; turns 2..pool_size+1 exhaust FALLBACK_LINES once.
        first_res = engine.respond("opening turn")
        assert first_res.message in responses.FIRST_TURN_FALLBACK_LINES

        cycle_one = [engine.respond(f"msg {i}").message for i in range(pool_size)]
        assert len(set(cycle_one)) == pool_size
        # Opening-specific lines must never reappear after turn 1
        assert not any(m in responses.FIRST_TURN_FALLBACK_LINES for m in cycle_one)

        # First draw of cycle two must not immediately repeat the last draw of cycle one
        first_of_cycle_two = engine.respond("boundary turn").message
        assert first_of_cycle_two != cycle_one[-1]


def test_seeded_determinism() -> None:
    inputs = ["hi", "", "hi", "exit", "how do i quit", "x" * 600, "test", "really exit"]
    eng_a = Engine(rng=random.Random(999))
    eng_b = Engine(rng=random.Random(999))

    seq_a = [eng_a.opening()] + [eng_a.respond(text) for text in inputs]
    seq_b = [eng_b.opening()] + [eng_b.respond(text) for text in inputs]
    assert seq_a == seq_b


def test_normalize_input_preserves_punctuation_and_normalizes_unicode_apostrophes() -> None:
    assert normalize_input("  Hello   WORLD?!  ") == "hello world?!"
    assert normalize_input("I can\u2019t go on") == "i can't go on"


def test_cli_runs_banner_turns_and_real_exit() -> None:
    inp = io.StringIO("hey there\nreally exit\n")
    out = io.StringIO()
    code = run_cli(engine=Engine(rng=random.Random(1)), input_stream=inp, output_stream=out)
    text = out.getvalue()

    assert code == 0
    assert "ABUSE (21st-Century Edition)" in text
    assert "Session summary: 1 turn | Score: 1" in text


def test_cli_eof_exits_cleanly() -> None:
    inp = io.StringIO("")
    out = io.StringIO()
    code = run_cli(engine=Engine(rng=random.Random(1)), input_stream=inp, output_stream=out)
    assert code == 0
    assert responses.EOF_EXIT_LINE.strip() in out.getvalue()


def test_cli_keyboard_interrupt_exits_cleanly() -> None:
    out = io.StringIO()
    code = run_cli(
        engine=Engine(rng=random.Random(1)),
        input_stream=_InterruptingInput(),  # type: ignore[arg-type]
        output_stream=out,
    )
    assert code == 0
    assert responses.INTERRUPT_EXIT_LINE.strip() in out.getvalue()

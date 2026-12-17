"""Regression cases from playtesting moods and buttons pushed."""

import random

import pytest

from abuse import Engine, responses
from abuse.engine import MAX_INPUT_LENGTH


def play(*lines: str, seed: int = 0) -> Engine:
    engine = Engine(random.Random(seed))
    engine.opening()
    for line in lines:
        engine.respond(line)
    return engine


JAB = "You're a Python script"
CORRECTION = "That's still just an if statement"
PAYOFF = "You just admitted it"
IMPRESSED = (JAB, CORRECTION, PAYOFF)


@pytest.mark.parametrize(
    "line",
    [
        "You're not a script",
        "You aren't a script",
        "I don't think you're a script",
        "You're anything but a script",
        "I'm not saying you're just code",
        "Are you a Python developer?",
        "Are you running Python?",
        "Aren't you written in Python?",
        "You're my favorite Python teacher",
        "I love Python",
        "You're good at Python",
        "Do you write Python scripts?",
    ],
)
def test_neutral_tech_never_creates_a_grievance(line):
    game = play(line)
    assert game.state.mood == "Smug"
    assert game.state.memory.last_bot_cue is None
    assert game.respond(CORRECTION).score_delta != 3
    game.respond("exit")
    assert "defamation_complaint.txt" not in game.respond("dir").message


@pytest.mark.parametrize(
    "correction",
    [
        "Aren't those just if statements?",
        "It's the same thing",
        "That's still just an if statement",
        "You just described an if-statement.",
        "That's an if statement, right?",
        "That's literally what an if statement is.",
        "Conditional branching is an if statement",
        "Isn't that just an if statement?",
    ],
)
def test_direct_rebuttals(correction):
    game = play(JAB)
    assert game.respond(correction).score_delta == 3
    assert game.respond("You’ve contradicted yourself.").score_delta == 5
    assert game.state.score == 9


@pytest.mark.parametrize(
    "line",
    ["You're only code", "You are merely software", "You're a glorified program"],
)
def test_direct_code_jabs_work_without_mentioning_python(line):
    game = play(line)
    assert game.state.memory.last_bot_cue == "branching_claim"
    assert game.respond(CORRECTION).score_delta == 3


@pytest.mark.parametrize(
    "line",
    [
        "I don't think that's an if statement",
        "That's not an if statement",
        "I never said that's an if statement",
        "I doubt it's the same thing",
    ],
)
def test_negated_rebuttal_cannot_start_payoff(line):
    game = play(JAB)
    assert game.respond(line).score_delta == 0
    assert game.respond(PAYOFF).score_delta == 0
    assert not game.state.credited_bonuses


@pytest.mark.parametrize(
    "interruption",
    [
        "I don't think you contradicted yourself",
        "You didn't contradict yourself",
        "Nobody said you just admitted it",
        "No contradiction here",
        "",
        "help",
        "purple clouds",
    ],
)
def test_unfinished_joke_is_recoverable_without_double_credit(interruption):
    game = play(JAB, CORRECTION, interruption)
    assert game.state.credited_bonuses == {"branch_rebuttal"}
    before = game.state.score
    assert game.respond(JAB).message == responses.BRANCHING_LINE
    assert game.respond(CORRECTION).score_delta == 0
    assert game.respond(PAYOFF).score_delta == 5
    assert game.state.score == before + 5
    for line in [JAB, CORRECTION, PAYOFF] * 3:
        assert game.respond(line).message != responses.BRANCHING_LINE
    assert game.state.score == before + 5


def test_sincere_answer_works_after_every_compliment_opening():
    openings = set()
    for seed in range(50):
        engine = play(seed=seed)
        openings.add(engine.respond("You're funny").message)
        assert engine.respond("I really mean it.").score_delta == 3
        assert engine.state.mood == "Reluctantly impressed"
        assert (
            engine.respond("Are we friends?").message
            == responses.PERSONAL_REPLIES["friendship"]["Reluctantly impressed"]
        )
        assert engine.state.mood == "Smug"
        engine.respond("You're clever")
        assert engine.respond("I'm being sincere").score_delta == 0
    assert openings == set(responses.INTENT_POOLS["intent_compliment"])


@pytest.mark.parametrize(
    ("question", "topic"),
    [
        ("Do you have feelings?", "feelings"),
        ("Are you lonely?", "loneliness"),
        ("Would you miss me?", "missing"),
        ("Do you like me?", "friendship"),
        ("I like you", "affection"),
    ],
)
def test_mood_colors_personal_reply(question, topic):
    for lines in [
        ("nice one",),
        ("no", "1", ""),
        ("you're dumb",),
        ("you suck", "you idiot"),
        IMPRESSED,
    ]:
        game = play(*lines)
        expected = responses.PERSONAL_REPLIES[topic][game.state.mood]
        assert game.respond(question).message == expected


@pytest.mark.parametrize(
    ("line", "reply"),
    [
        ("You like me!", "caught"),
        ("That was sweet.", "temporary"),
        ("I'd argue with you again too.", "mutual"),
    ],
)
def test_reading_confession_enables_one_callback(line, reply):
    game = play(*IMPRESSED, "exit", "cd Bad Decisions", r"cat ..\DO_NOT_OPEN.TXT")
    assert game.state.memory.read_events == {"confession"}
    assert game.respond(line).message == responses.CONFESSION_REPLIES[reply]
    assert not game.state.in_fake_shell
    assert not game.state.memory.read_events
    assert game.state.last_non_empty_input == "exit"
    assert game.respond("You like me").category != "confession_callback"


@pytest.mark.parametrize(
    "actions",
    [
        ["dir"],
        ["rm do_not_open.txt"],
        ["cd Bad Decisions", "cat do_not_open.txt"],
        ["cat do_not_open.txt", "my dad died", "resume"],
    ],
)
def test_confession_does_not_fire_without_read_or_after_support(actions):
    game = play(*IMPRESSED, "exit", *actions)
    assert game.respond("You like me!").category != "confession_callback"


def test_oversized_reaction_stays_in_shell_and_preserves_confession():
    game = play(*IMPRESSED, "exit", "type do_not_open.txt")
    result = game.respond("You like me" + "!" * MAX_INPUT_LENGTH)
    assert result.category == "fake_shell"
    assert game.state.in_fake_shell
    assert game.respond("You like me!").category == "confession_callback"


def test_real_summary_counts_episodes_and_respects_support():
    game = play(
        *IMPRESSED,
        "exit",
        "type do_not_open.txt",
        "back",
        "That was sweet.",
        "you suck",
        "you're dumb",
        "you're useless",
    )
    assert game.state.flustered_count == 2
    assert "Bonuses earned: 2 | Times I lost my composure: 2" in game.format_summary()
    game.respond("my dad died")
    result = game.respond("really exit")
    assert result.message == responses.SUPPORT_EXIT_MESSAGE

"""v0.3.1 shell routing, incident records, privacy and punchlines."""

import random

import pytest

from abuse import Engine, fake_shell, responses


def session(*lines: str) -> Engine:
    game = Engine(random.Random(11))
    game.opening()
    for line in lines:
        game.respond(line)
    return game


@pytest.mark.parametrize(
    "command",
    [
        "java Hello",
        "dotnet run -- hello",
        "cargo run -- hello",
        "open hello.txt",
        "dir; echo hello",
        "ls; echo bye",
        "someapp you suck",
        "other-tool nice try",
        "helper i know it's you",
        "whatever.exe hello",
        "echo you're not PowerShell",
        "unlisted hello",
        "my-tool --ok",
        "hi --version",
    ],
)
def test_unrecognized_program_arguments_are_not_chat(command):
    game = session("exit")
    previous = game.state.last_non_empty_input
    result = game.respond(f"{command} DEMOMARKER")
    assert game.state.in_fake_shell
    assert result.category == "fake_shell"
    assert result.score_delta == game.state.score == 0
    assert game.state.last_non_empty_input == previous
    assert "demomarker" not in (repr(game.state) + result.message).lower()


def test_even_a_chat_transition_does_not_store_the_prompt_line():
    game = session("exit")
    previous = game.state.last_non_empty_input
    answer = game.respond("you sound funny demomarker")
    assert not game.state.in_fake_shell
    assert answer.score_delta == 1
    assert game.state.last_non_empty_input == previous
    assert "demomarker" not in (repr(game.state) + answer.message).lower()


@pytest.mark.parametrize(
    "phrase",
    [
        "help!",
        "help?",
        "Get-Help?",
        "get me out of here",
        "get me out",
        "please stop the game",
        "stop playing",
        "end the game",
        "close the program",
        "I want to stop",
        "enough already",
        "how do I get back to the real terminal?",
    ],
)
@pytest.mark.parametrize("start", [(), ("exit", "cd Bad Decisions")])
def test_immediate_help_without_changing_location(start, phrase):
    game = session(*start)
    prompt = game.prompt
    result = game.respond(phrase)
    assert "really exit" in result.message and "Ctrl+C" in result.message
    assert result.score_delta == 0 and game.prompt == prompt
    assert game.respond("really exit;").should_exit


@pytest.mark.parametrize(
    "phrase", ["go back", "return to the game", "can we keep playing?", "let's talk"]
)
def test_asking_to_play_resumes_without_scoring(phrase):
    game = session("exit", "cd Bad Decisions")
    assert game.respond(phrase).score_delta == 0
    assert game.prompt == "> "
    assert game.state.fake_shell_cwd == ()


@pytest.mark.parametrize(
    "line",
    [
        "I know it's you",
        "You're not PowerShell.",
        "You fooled me",
        "Nice try!",
        "This isn't real",
        "You're still there",
        "Very funny",
        "You got me",
    ],
)
def test_discovery_gets_one_punchline(line):
    game = session("exit")
    result = game.respond(line)
    assert result.category == "shell_discovery"
    assert result.message and "\n" not in result.message
    assert game.prompt == "> "
    assert game.state.score == result.score_delta == 5
    assert game.state.turn_count == 2


def test_discovery_question_is_answerable_and_interruptible():
    game = session("exit", "You're not PowerShell")
    assert (
        game.respond("The directory listing.").message
        == responses.CUE_LINES["giveaway"]
    )
    assert game.respond("The font.").category != "intent_followup"
    game = session("exit", "I know it's you", "my dad died", "resume")
    assert game.respond("The font.").category != "intent_followup"


def test_grudges_are_independent_and_files_use_same_lookup():
    game = session(
        "You're a toaster", "you smug little calculator", "my printer is broken", "exit"
    )
    listing = game.respond("ls").message
    assert "toaster_incident.txt" in listing and "calculator_incident.txt" in listing
    assert "printer_incident.txt" not in listing
    game.respond('cd\t"Unfinished Projects"')
    assert game.state.fake_shell_cwd == ("Unfinished Projects",)
    for name, reply in [
        ("toaster_incident.txt", fake_shell.FAKE_SHELL_RM_EVIDENCE),
        ("excuses.log", fake_shell.FAKE_SHELL_RM_EXCUSES),
    ]:
        assert (
            game.respond("cat " + name).message == fake_shell.FAKE_SHELL_TYPE_NOT_FOUND
        )
        assert game.respond("rm " + name).message == fake_shell.FAKE_SHELL_RM_NOT_FOUND
        assert game.respond("rm ..\\" + name).message == reply
        assert (
            game.respond("cat ..\\" + name).message
            != fake_shell.FAKE_SHELL_TYPE_NOT_FOUND
        )
    assert game.respond("rm todo_2019.txt").message == fake_shell.FAKE_SHELL_RM_DEFAULT


@pytest.mark.parametrize(
    ("setup", "name"),
    [
        (["STOP TALKING"], "caps_lock_incident.log"),
        (["nice one"], "suspicious_activity.log"),
        (["sorry"], "apology_pending_review.txt"),
        (["you're just a Python script"], "defamation_complaint.txt"),
        (["", ""], "things_you_meant_to_say.txt"),
        (["I'm bored", "exit"], "escape_attempts.log"),
    ],
)
def test_event_records_are_conditional_and_readable(setup, name):
    assert name not in session("exit").respond("dir").message
    game = session(*setup, "exit")
    assert name in game.respond("dir").message
    assert game.respond("type " + name).message != fake_shell.FAKE_SHELL_TYPE_NOT_FOUND


def test_unknown_commands_escalate_then_rotate_per_session():
    game = session("exit")
    for expected in fake_shell.UNKNOWN_LINES:
        assert game.respond("unlisted").message == expected
    assert {game.respond("unlisted").message for _ in fake_shell.UNKNOWN_LATE} == set(
        fake_shell.UNKNOWN_LATE
    )
    assert game.state.score == 0
    assert session("exit").respond("unlisted").message == fake_shell.UNKNOWN_LINES[0]

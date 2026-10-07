#Name: Jared Kelly
#Prof: Dr.Schwesinger
#Date: 10/5/2026
#Purpose: testing

import pytest

import subprocess
import sys
from pathlib import Path

from main import GameState, evaluate, can_complete, Search


#Name: test_empty_board
#Param: none
#Return: none
#Purpose: verify that an empty board is balanced for both players
def test_empty_board():
    state = GameState.from_line("B 0 0 0 0 0 0 0 0 0 0")

    assert evaluate(state, "B") == 0
    assert evaluate(state, "R") == 0


#Name: test_terminal_scores
#Param: line-input state containing a winner, winner-player who has won,
#       loser-player who has lost
#Return: none
#Purpose: verify winning and losing scores for both colors
@pytest.mark.parametrize("line, winner, loser", [
    ("R 0 1 2 3 4 0 7 9 12 18", "B", "R"),
    ("B 0 7 9 12 18 0 1 2 3 4", "R", "B"),
])
def test_terminal_scores(line, winner, loser):
    state = GameState.from_line(line)

    assert evaluate(state, winner) == 2
    assert evaluate(state, loser) == -2


#Name: test_center_control
#Param: none
#Return: none
#Purpose: verify that a central piece scores higher than a corner piece
def test_center_control():
    center = GameState.from_line("R 0 0 0 0 15 0 0 0 0 0")
    corner = GameState.from_line("R 0 0 0 0 1 0 0 0 0 0")

    assert evaluate(center, "B") > evaluate(corner, "B")


#Name: test_nonterminal_scores
#Param: line-input state where neither player has won
#Return: none
#Purpose: verify score bounds and opposite scoring perspectives
@pytest.mark.parametrize("line", [
    "R 0 0 0 0 15 0 0 0 0 0",
    "B 0 0 12 20 30 0 0 1 2 3",
    "B 1 3 5 13 15 8 10 12 20 22",
])
def test_nonterminal_scores(line):
    state = GameState.from_line(line)

    assert state.get_winner() is None

    black_score = evaluate(state, "B")
    red_score = evaluate(state, "R")

    assert -1 < black_score < 1
    assert -1 < red_score < 1
    assert black_score == -red_score


#Name: test_can_complete
#Param: pieces-player's occupied positions, drop_phase-whether dropping is active,
#       expected-whether the player should be able to complete the pattern
#Return: none
#Purpose: check inventory and movement restrictions on immediate winning threats
@pytest.mark.parametrize("pieces, drop_phase, expected", [
    ({1, 2, 3}, True, True),
    ({1, 2, 3, 10, 30}, True, False),
    ({1, 2, 3, 10, 30}, False, True),
    ({1, 2, 3, 20, 30}, False, False),
])
def test_can_complete(pieces, drop_phase, expected):
    pattern = {1, 2, 3, 4}

    assert can_complete(pieces, pattern, 4, drop_phase) == expected


#Name: test_immediate_win
#Param: line-input state with an immediate winning move,
#       algorithm-search variant used to select the move
#Return: none
#Purpose: verify both algorithms find a winning move for either color
@pytest.mark.parametrize("algorithm", ["minimax", "alphabeta"])
@pytest.mark.parametrize("line", [
    "B 0 0 1 2 3 0 0 12 20 30",
    "R 0 0 12 20 30 0 0 1 2 3",
])
def test_immediate_win(line, algorithm):
    state = GameState.from_line(line)
    engine = Search(evaluate)

    assert engine.choose_move(state, 2, algorithm) == (0, 4)
    assert engine.chosen_move_score == 2


#Name: test_block_opponent
#Param: none
#Return: none
#Purpose: verify both algorithms block an immediate loss and agree on its score
def test_block_opponent():
    state = GameState.from_line("B 0 0 12 20 30 0 0 1 2 3")
    minimax = Search(evaluate)
    alphabeta = Search(evaluate)

    assert minimax.choose_move(state, 2, "minimax") == (0, 4)
    assert alphabeta.choose_move(state, 2, "alphabeta") == (0, 4)
    assert minimax.chosen_move_score == alphabeta.chosen_move_score
    assert -1 < minimax.chosen_move_score < 1
    assert minimax.max_depth == alphabeta.max_depth == 2
    assert alphabeta.nodes_evaluated <= minimax.nodes_evaluated


#Name: test_empty_board_search
#Param: none
#Return: none
#Purpose: verify algorithm agreement and the full minimax leaf count
def test_empty_board_search():
    state = GameState.from_line("B 0 0 0 0 0 0 0 0 0 0")
    minimax = Search(evaluate)
    alphabeta = Search(evaluate)

    minimax_move = minimax.choose_move(state, 2, "minimax")
    alphabeta_move = alphabeta.choose_move(state, 2, "alphabeta")

    assert minimax_move == alphabeta_move
    assert minimax_move in state.get_moves()
    assert minimax.chosen_move_score == alphabeta.chosen_move_score
    assert minimax.nodes_evaluated == 1260
    assert alphabeta.nodes_evaluated <= minimax.nodes_evaluated
    assert minimax.max_depth == alphabeta.max_depth == 2


#Name: test_repeat_search
#Param: algorithm-search variant to run twice
#Return: none
#Purpose: verify repeatable results and metrics reset between searches
@pytest.mark.parametrize("algorithm", ["minimax", "alphabeta"])
def test_repeat_search(algorithm):
    state = GameState.from_line("B 0 0 12 20 30 0 0 1 2 3")
    engine = Search(evaluate)

    first_move = engine.choose_move(state, 2, algorithm)
    first_metrics = (
        engine.chosen_move_score,
        engine.nodes_evaluated,
        engine.max_depth
    )

    second_move = engine.choose_move(state, 2, algorithm)
    second_metrics = (
        engine.chosen_move_score,
        engine.nodes_evaluated,
        engine.max_depth
    )

    assert first_move == second_move
    assert first_metrics == second_metrics


#Name: test_agent_output
#Param: algorithm-search variant passed to the command-line agent
#Return: none
#Purpose: verify the exact move and metrics output from a separate process
@pytest.mark.parametrize("algorithm", ["minimax", "alphabeta"])
def test_agent_output(algorithm):
    agent = Path(__file__).resolve().with_name("main.py")

    result = subprocess.run(
        [sys.executable, str(agent), algorithm, "1"],
        input="B 0 0 1 2 3 0 0 12 20 30\n",
        capture_output=True,
        text=True,
        timeout=10
    )

    assert result.returncode == 0
    assert result.stdout == "0 4\n"
    assert result.stderr == f"{algorithm},30,1,2\n"


#Name: test_agent_eof
#Param: none
#Return: none
#Purpose: verify the agent exits cleanly when no state is provided
def test_agent_eof():
    agent = Path(__file__).resolve().with_name("main.py")

    result = subprocess.run(
        [sys.executable, str(agent), "minimax", "1"],
        input="",
        capture_output=True,
        text=True,
        timeout=10
    )

    assert result.returncode == 0
    assert result.stdout == ""
    assert result.stderr == ""


#Name: test_diamond_win
#Param: none
#Return: none
#Purpose: verify that four pieces surrounding an empty center form a win
def test_diamond_win():
    state = GameState.from_line("R 0 2 7 9 14 0 4 6 20 30")

    assert state.get_winner() == "B"


#Name: test_offset_pairs_not_win
#Param: none
#Return: none
#Purpose: verify that offset pairs are not incorrectly treated as a diamond
def test_offset_pairs_not_win():
    state = GameState.from_line("R 0 2 3 9 10 0 1 6 18 24")

    assert state.get_winner() is None

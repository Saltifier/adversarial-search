#Name: Jared Kelly
#Prof: Dr.Schwesinger
#Date: 10/5/2026
#Purpose: evaluate the game states

#Name: evaluate
#Param: state-game state to score, player-player whose perspective is scored
#Return: positive for win, negative for loss, otherwise zero
#Prupose: provide a basic eval for the search
def evaluate(state, player):
    winner = state.get_winner()

    if winner == player:
        return 2

    if winner is not None:
        return -2


    if player == "B":
        opponent = "R"
    else:
        opponent = "B"

    patterns = state.get_win_patterns()
    score = score_player(state, player, patterns)
    score -= score_player(state, opponent, patterns)

    #unfinished games
    return score / (abs(score) + 1)

    
#Name: score_player
#Param: state-game state being evaluated, player-player whose pieces are scored, patterns- list of winning patters
#Return: positional score for players pieces
#Purpose: score center control
def score_player(state, player, patterns):
    if player == "B":
        pieces = set(state.black)
    else:
        pieces = set(state.red)

    pieces.discard(0)
    occupied = set(state.black + state.red)
    occupied.discard(0)
    opponents = occupied - pieces
    drop_phase = 0 in state.black or 0 in state.red

    score = 0

    for position in pieces:
        row, col = divmod(position - 1, 6)
        center = 10 - abs(2 * row - 5) - abs(2 * col - 5)
        score += 3 * center

    weights = (0, 1, 10, 100, 1000)
    winning_targets = set()

    for pattern in patterns:
        pattern = set(pattern)

        #a opponents piece perventing completion
        if pattern & opponents:
            continue

        count = len(pattern & pieces)
        score += weights[count]

        if count != 3:
            continue

        target = next(iter(pattern - pieces))

        if can_complete(pieces, pattern, target, drop_phase):
            winning_targets.add(target)

    if len(winning_targets) >= 2:
        score += 300
    
    return score

#Name: can_complete
#Param: pieces-set of player occupied positions, pattern-winning pattern with 3 pieces, target-empty position to complete pattern
#Param: drop_phase-whether either player still has a unplaced piece
#Return: true if player can complete in one move
#Purpose: check a potential winning destination
def can_complete(pieces, pattern, target, drop_phase):
    if drop_phase:
        return len(pieces) < 5

    target_row, target_col = divmod(target -1, 6)

    #moving a piece in the pattern would break it
    for source in pieces - pattern:
        row, col = divmod(source - 1, 6)

        if abs(row - target_row) <= 1 and abs(col - target_col) <= 1:
                return True

    return False

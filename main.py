#Name: Jared Kelly
#Prof: Dr.Schwesinger
#Date: 10/5/2026
#Purpose: read a game state and output the move

import sys

from dataclasses import dataclass

#Name:GameState
#Param: player-player whose turn it is, black-sorted Black piece positions,
#       red-sorted Red piece positions
#Purpose: represent the current turn and both players' inventories
@dataclass(frozen=True)
class GameState:
    player: str
    black: tuple[int, ...]
    red: tuple[int, ...]

    #Name: from_line
    #Param: cls-class used to construct the state,
    #       line-input containing the player followed by ten piece positions
    #Return: GameState with sorted inventories that retain unplaced zeros
    #Purpose: parse and validate an input state
    @classmethod
    def from_line(cls, line):
        parts = line.split()

        if len(parts) != 11:
            raise ValueError("Expected player and ten piece positions")

        player = parts[0]
        if player not in ("B", "R"):
            raise ValueError("Player must be B or R")

        positions = [int(position) for position in parts[1:]]

        if any(position < 0 or position > 36 for position in positions):
            raise ValueError("Piece positions must be between 0 and 36")

        #ignore unplaced pieces
        placed_positions = [
            position for position in positions if position != 0
        ]

        if len(placed_positions) != len(set(placed_positions)):
            raise ValueError("Placed pieces cannot occupy the same square")

        black = tuple(sorted(positions[:5]))
        red = tuple(sorted(positions[5:]))

        return cls(player, black, red)

    #Name: get_moves
    #Param: self-current game state
    #Return: sorted list of moves
    #Purpose: select drop or slide move generation for the current player
    def get_moves(self):
        if self.player == "B":
            pieces = self.black
        else:
            pieces = self.red

        occupied = set(self.black + self.red)
        occupied.discard(0)

        if 0 in self.black or 0 in self.red:
            return self.get_drop_moves(pieces, occupied)

        return self.get_slide_moves(pieces, occupied)

    #Name: get_drop_moves
    #Param: self-current game state, pieces-current players inventory,
    #       occupied-set of positions already containing pieces
    #Return: list of drop moves sorted by destination
    #Purpose: find empty squares for an unplaced piece
    def get_drop_moves(self, pieces, occupied):
        if 0 not in pieces:
            return []

        moves = []
        for target in range(1, 37):
            if target not in occupied:
                moves.append((0, target))

        return moves

    #Name: get_slide_moves
    #Param: self-current game state, pieces-current players inventory,
    #       occupied-set of positions already containing pieces
    #Return: list of slide moves sorted by source and destination
    #Purpose: find adjacent empty squares for each placed piece
    def get_slide_moves(self, pieces, occupied):
        directions = (
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        )
        moves = []

        for source in pieces:
            row, col = divmod(source - 1, 6)

            for row_change, col_change in directions:
                new_row = row + row_change
                new_col = col + col_change

                if not (0 <= new_row < 6 and 0 <= new_col < 6):
                    continue

                target = new_row * 6 + new_col + 1
                if target in occupied:
                    continue

                moves.append((source, target))

        return sorted(moves)

    #Name: apply_move
    #Param: self-current game state, move-legal (source, destination) pair
    #Return: new GameState with the move applied and the other player's turn
    #Purpose: apply a legal move without changing the original state
    def apply_move(self, move):
        source, target = move

        if self.player == "B":
            pieces = list(self.black)
        else:
            pieces = list(self.red)

        pieces[pieces.index(source)] = target
        updated_pieces = tuple(sorted(pieces))

        if self.player == "B":
            return GameState("R", updated_pieces, self.red)

        return GameState("B", self.black, updated_pieces)

    #Name: get_win_patterns
    #Param: none
    #Return: list of tuples containing positions in each winning pattern
    #Purpose: generate lines, regular squares, and diamonds within the board
    @staticmethod
    def get_win_patterns():
        shapes = (
            #horizontal, vertical, and diagonal lines
            ((0, 0), (0, 1), (0, 2), (0, 3)),
            ((0, 0), (1, 0), (2, 0), (3, 0)),
            ((0, 0), (1, 1), (2, 2), (3, 3)),
            ((0, 0), (1, -1), (2, -2), (3, -3)),

            #square
            ((0, 0), (0, 1), (1, 0), (1, 1)),

            #diamond
            ((0, 1), (1, 0), (1, 2), (2, 1))
        )
        patterns = []

        for position in range(1, 37):
            row, col = divmod(position - 1, 6)

            for shape in shapes:
                squares = [
                    (row + row_change, col + col_change)
                    for row_change, col_change in shape
                ]

                if any(r < 0 or r >= 6 or c < 0 or c >= 6
                       for r, c in squares):
                    continue

                pattern = tuple(r * 6 + c + 1 for r, c in squares)
                patterns.append(pattern)

        return patterns

    #Name: get_winner
    #Param: self-current game state
    #Return: B or R if that player has won, otherwise None
    #Purpose: check whether either player occupies a complete winning pattern
    def get_winner(self):
        black = set(self.black)
        red = set(self.red)

        for pattern in self.get_win_patterns():
            if black.issuperset(pattern):
                return "B"

            if red.issuperset(pattern):
                return "R"

        return None


#Name: evaluate
#Param: state-game state to score, player-player whose perspective is scored
#Return: 2 for a win, -2 for a loss, otherwise a score between -1 and 1
#Purpose: evaluate terminal outcomes or compare positional strengths
def evaluate(state, player):
    winner = state.get_winner()

    if winner == player:
        return 2

    if winner is not None:
        return -2

    patterns = state.get_win_patterns()

    #player about to move wins before opponent can respond
    if has_immediate_win(state, patterns):
        if state.player == player:
            return 1.5
        return -1.5



    if player == "B":
        opponent = "R"
    else:
        opponent = "B"

    
    score = score_player(state, player, patterns)
    score -= score_player(state, opponent, patterns)

    return score / (abs(score) + 1)

#Name: has_immediate_win
#Param: state-current game state, patterns-list of winning position patterns
#Return: true if current player can complete a win in 1 move
#Purpose: identify a immediate win
def has_immediate_win(state, patterns):
    if state.player == "B":
        pieces = set(state.black)
        opponents = set(state.red)
    else:
        pieces = set(state.red)
        opponents = set(state.black)

    pieces.discard(0)
    opponents.discard(0)
    drop_phase = 0 in state.black or 0 in state.red

    for pattern in patterns:
        pattern = set(pattern)

        if pattern & opponents:
            continue

        if len(pattern & pieces) != 3:
            continue

        target = next(iter(pattern - pieces))

        if can_complete(pieces, pattern, target, drop_phase):
            return True

    return False

#Name: score_player
#Param: state-game state being evaluated, player-player whose pieces are scored,
#       patterns-list of winning position patterns
#Return: positional score for one player
#Purpose: score center control, shape potential, and multiple winning threats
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

    weights = (0, 1, 10, 100, 10000)
    winning_targets = set()

    for pattern in patterns:
        pattern = set(pattern)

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
#Param: pieces-player's occupied positions,
#       pattern-winning pattern containing exactly three of the player's pieces,
#       target-empty position needed to complete the pattern,
#       drop_phase-whether either player still has an unplaced piece
#Return: true if the player can complete the pattern in one move
#Purpose: check whether a potential winning destination is legally reachable
def can_complete(pieces, pattern, target, drop_phase):
    if drop_phase:
        return len(pieces) < 5

    target_row, target_col = divmod(target - 1, 6)

    for source in pieces - pattern:
        row, col = divmod(source - 1, 6)

        if abs(row - target_row) <= 1 and abs(col - target_col) <= 1:
            return True

    return False


#Name: Search
#Purpose: select moves using minimax or alpha-beta and track search metrics
class Search:

    #Name: __init__
    #Param: self-search object, evaluation-function scoring a state for a player
    #Return: none
    #Purpose: store the evaluation function and initialize metrics
    def __init__(self, evaluation):
        self.evaluation = evaluation
        self.nodes_evaluated = 0
        self.max_depth = 0
        self.chosen_move_score = 0

    #Name: choose_move
    #Param: self-search object, state-starting state,
    #       depth-maximum number of moves to explore,
    #       algorithm-search variant, either minimax or alphabeta
    #Return: best move, or None if no move is available
    #Purpose: reset metrics and start the selected search
    def choose_move(self, state, depth, algorithm):
        if depth < 1:
            raise ValueError("Search depth must be at least one")

        if algorithm not in ("minimax", "alphabeta"):
            raise ValueError("Algorithm must be minimax or alphabeta")

        self.nodes_evaluated = 0
        self.max_depth = 0
        self.chosen_move_score = 0
        pruning = algorithm == "alphabeta"

        score, move = self.search(
            state, depth, 0, state.player,
            float("-inf"), float("inf"), pruning
        )
        self.chosen_move_score = score

        return move

    #Name: evaluate_leaf
    #Param: self-search object, state-state being evaluated,
    #       player-player whose perspective is scored
    #Return: evaluation score and None because no move is selected at a leaf
    #Purpose: count an evaluation call and score a search leaf
    def evaluate_leaf(self, state, player):
        self.nodes_evaluated += 1
        return self.evaluation(state, player), None

    #Name: search
    #Param: self-search object, state-current state,
    #       remaining-number of additional moves allowed in this branch,
    #       ply-number of moves explored from the starting state,
    #       player-player whose score is being maximized,
    #       alpha-lower bound established for the maximizing player,
    #       beta-upper bound established for the minimizing player,
    #       pruning-whether alpha-beta pruning is enabled
    #Return: best score and move, or a score bound and move after a cutoff
    #Purpose: recursively explore moves with optional alpha-beta pruning
    def search(self, state, remaining, ply, player, alpha, beta, pruning):
        self.max_depth = max(self.max_depth, ply)

        if remaining == 0 or state.get_winner() is not None:
            return self.evaluate_leaf(state, player)

        moves = state.get_moves()
        if not moves:
            return self.evaluate_leaf(state, player)

        maximizing = state.player == player
        best_move = None

        if maximizing:
            best_score = float("-inf")
        else:
            best_score = float("inf")

        for move in moves:
            next_state = state.apply_move(move)
            score, _ = self.search(
                next_state, remaining - 1, ply + 1, player,
                alpha, beta, pruning
            )

            #retain the first sorted move on ties
            if maximizing and score > best_score:
                best_score = score
                best_move = move
            elif not maximizing and score < best_score:
                best_score = score
                best_move = move

            if not pruning:
                continue

            if maximizing:
                alpha = max(alpha, best_score)
            else:
                beta = min(beta, best_score)

            if alpha >= beta:
                break

        return best_score, best_move


#Name: main
#Param: none
#Return: zero for successful or one for invalid input
#Purpose: read command line args and stdin, run search, output results
def main():
    if len(sys.argv) != 3:
        return 1

    algorithm = sys.argv[1]

    if algorithm not in ("minimax", "alphabeta"):
        return 1

    try: 
        depth = int(sys.argv[2])
    except ValueError:
        return 1

    if depth < 1:
        return 1

    engine = Search(evaluate)
    
    for line in sys.stdin:
        if not line.strip():
            continue

        try:
            state = GameState.from_line(line)
        except ValueError:
            return 1

        move = engine.choose_move(state, depth, algorithm)

        if move is None:
            return 1

        source, target = move
        print(f"{source} {target}", flush=True)

        print(
            f"{algorithm},{engine.nodes_evaluated},"
            f"{engine.max_depth},{engine.chosen_move_score}",
            file=sys.stderr,
            flush=True
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())

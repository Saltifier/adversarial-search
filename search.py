#Name: Jared Kelly
#Prof: Dr.Schwesinger
#Date: 10/5/2026
#Purpose: perform minmax and alpha-beta search and track metrics

#Name: Search
#Purpose: choose moves using a evaluation function
class Search:
    #Name: __init__
    #Param: self-search object, evaluation-function scoring a state
    #Return: none
    #Purpose: store the evaluation function and initilization
    def __init__(self, evaluation):
        self.evaluation = evaluation
        self.nodes_evaluated = 0
        self.max_depth = 0
        self.chosen_move_score = 0

    #Name: choose_move
    #Param: self-search obj, state-starting game state, depth-maxmmum number of move to explore
    #Param: algorithm- either minimax or alphabeta
    #Return: best move, or none for a finished game
    #Purpose: reset metrics and start a minimax search
    def choose_move(self, state, depth, algorithm):
        if depth < 1:
            raise ValueError("search depth must be at least 1")

        if algorithm not in ("minimax", "alphabeta"):
            raise ValueError("Algorithm must be minimax or alphabeta")


        self.nodes_evaluated = 0
        self.max_depth = 0
        self.chosen_move_score = 0

        pruning = algorithm == "alphabeta"

        score, move = self.search(state, depth, 0, state.player, float("-inf"), float("inf"), pruning)
        self.chosen_move_score = score

        return move

    #Name: evaluate_leaf
    #Param:self-search obj, state-game state being eval, player-player whose perspective is scored
    #Return: evaluation score and None because no move is selected at a leaf
    #Purpose: count an evaluation call and score a search leaf
    def evaluate_leaf(self, state, player):
        self.nodes_evaluated += 1
        return self.evaluation(state, player), None

    #Name:search
    #Param: self-search obj, state-current game state, remaining-number of additional moves allowed on branch
    #Param: ply-number of moves explored from starting, player-players whose score the search is trying to max
    #Param: alpha-best lower bound established, beta-best upper bound established
    #Param: pruning-whether alphabeta pruning is enabled
    #Return: best score and corresponding move
    #Purpose: recursively explore moves using minimax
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

            #remaining moves cant improve ancestors decision
            if alpha >= beta:
                break

        return best_score, best_move

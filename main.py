#Name: Jared Kelly
#Prof: Dr.Schwesinger
#Date: 10/5/2026
#Purpose: read a game state and output the move

import sys

from game import GameState
from evaluation import evaluate
from search import Search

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

    line = sys.stdin.readline()

    #empty input means EOF
    if not line:
        return 0

    try: 
        state = GameState.from_line(line)
    except ValueError:
        return 1

    engine = Search(evaluate)
    move = engine.choose_move(state, depth, algorithm)

    #no move format specified
    if move is None:
        return 1

    source, target = move
    print(f"{source} {target}", flush = True)


#    print("algorithm,nodes_evaluated,max_depth,chosen_move_score")
    print(
            f"{algorithm},{engine.nodes_evaluated},"
            f"{engine.max_depth},{engine.chosen_move_score}",
            file = sys.stderr,
            flush = True
            )

    return 0

if __name__ == "__main__":
    sys.exit(main())

# Project 3: Adversarial Search

Author: Jared Kelly
Prof: Dr.Schwesinger
Date: 10/13/2026
Purpose: Readme markdown file

# Files
- main.py: game state, legal moves, winning patters, evaluations, search, command line interface
- benchmark.py: runs main.py and collects the benchmarking results
- benchmark.csv: core metrics for 30 second runs
- benchmark_log.txt: case names, depths, moves, elapsed times, and comparisons for analysis of the 30second
- benchmark_5.csv: metrics for the 5 second runs
- benchmark_log5.txt: case names, depths, moves, elapsed times, and comparisons for analysis of the 5 second
- test.py: tests for before I had the CLI running and runner from prof.

# How to run

main.py:  python3 main.py <algorithm> <depth>

for a specific state:
echo "B 0 0 0 0 0 0 0 0 0 0" | python3 main.py <algorithm> <depth>

Input consists of the current player (B or R), five Black positions, five Red positions. Zero represents an unplaced piece.

The program reads states from stdin until EOF. For each state, stdout receives the selected move as source destination, followed by a newline and a immediate flush. A source of zero represents a drop.

To read a state from a file and capture the streams separately:

python3 main.py <algorithm> <depth> < input.txt > move.txt 2> metrics.txt

## Tests how to run
python3 -m pytest test.py -v



# Benchmark.py

## How to run
benchmark.py: python3 benchmark.py

## Information
The script in its current state tests 8 drop phase positions and six slide phase positions with both algorithms at depths 1-3. There are a total of 84 searches at both the 5 second and 30 second timeout limits.

Each search runs the agent as a subprocess. The script then sends the state through stdin, captures stdout and stderr, and validates the returned move and metrics.

benchmark.csv contains the necessary header:
algorith,nodes_evaluated,max_depth,chosen_move_score

All validated metric rows follow the header. 

benchmark_log.txt records the cases, requested depths, elapsed times, moves, and timeout information.

A timeout stops the subprocess without adding a new metric row.

Each benchmark execution attempts 84 searches. The current configuration uses 
max_depth = 3 and timeout = 30 in benchmark.py.

The five second experiment was run separately by setting timeout = 5.
Output files are overwritten on execution so the 5 second results were copied to benchmark_5.csv and benchmark_log5.txt.

# State-space and Evaluation Function Design

## State representation

The board contains 36 squares numbered by row:
| | | | | | |
| --- | --- | --- | --- | --- | --- |
|1|2|3|4|5|6|
|7|8|9|10|11|12|
|13|14|15|16|17|18|
|19|20|21|22|23|24|
|25|26|27|28|29|30|
|31|32|33|34|35|36|

For an occupied position, its zero based coordinates are:

row, column = divmod(position - 1, 6)

A state contains the current player and two sorted tuples of five piece positions.

Zero represents pieces waiting to be placed. The frozen GameState dataclass prevents existing states from being changed when generating new states.

During the drop phase, moves place a piece on a empty square, after all 10 pieces, moves slide a piece to an empty horizontal, vertical, or diagonal neighbor.

Drop moves are ordered by destination. Slide moves are ordered by source and then destination. Equal search scores keep the first move in this ordering.

## Evaluation Function
Scores are calculated from the perspective of the player choosing the move. Positive values favor that player while negative ones favor the opponent.

Completed wins receive 2 and losses receive a -2. If the player whose turn it is can win with one legal move, the evaluation is 1.5 or -1.5 according to who benifits.

Other positions use center control, shape potential, and fork potential.

### Center control
For a piece at zero-based coordinates (r, c), its contribution is:
C(r, c) = 3 x (10 - |2r - 5| - |2c - 5|)

A corner contributes zero, while one of the four central squares contributes 24. This favors positions that can participate in multiple winning patterns.

### Shape Potential
The program checks 4 piece horizontal, vertical, diagonal, 2x2 squares, and diamond shaped tilted squares. For example 2,7,9, 14 form a diamond.

A pattern containing an opponents piece contributes nothing. Otherwise, its contribution depends on the number of the players pieces:

|Pieces in pattern | Weight |
| --- | ---: |
| 0                 | 0 |
| 1                 | 1 |
| 2                 | 10 |
| 3                 | 100 |

Completed patterns are handled by the win check. Larger weights for nearly completed patterns prioritize threats over isolated pieces.

### Fork Potential
A player receives a bonus of 300 when at least two distinct empty destinations can legally complete winning patterns. During sliding, the completing move must preserve the pieces already in the pattern.

For player p, the positional total is:

S(p) = center contributions + shape contributions + fork bonus

The difference between the two players is normalized:

difference = S(player) - S(opponent)
evaluation = difference / (|difference| + 1)

This keeps ordinary positional evaluations strictly between -1 and 1, below immediate win and terminal scores. These values are heuristic scores not probablilities.

# Search Performance
nodes_evaluated counts calls to the evaluation function, including terminal states and dept limit states. It does not count every internal search node or only unique positions.

All 84 searches completed under the 30 second limit. All 42 minimax and alpha-beta runs selected the same move and reported the same score.

The following table totals evaluations across the same 14 positions at each depth:

| Search Depth | Minimax eval | Alpha-Beta eval | Reduction |
| --- | ---: | ---: | ---: |
| 1 | 383 | 383| 0.00% |
| 2 | 11,122 | 3,321 | 70.14% |
| 3 | 310,414 | 43,701 | 85.92% |

Reduction is calculated as:
100 x (Minimax eval - Alpha-Beta eval) / Minimax eval

At depth 1, both algorithms evaluate every immediate successor, so pruning provides no reduction. At deeper leves Alpha-Beta skips branches that cannot improve the current decision.

The benefit varies by position. These depth 3 examples show both game phases:
| Position | minimax eval | alpha-beta eval | reduction | minimax sec | alpha-beta sec |
| --- | ---: | ---: | ---: | ---: | ---: |
| Empty drop board | 42,840 | 8,417 | 80.35% | 28.288 | 5.688 |
| Drop diagonal threat | 25,290 | 116 | 99.54% | 14.581 | 0.146 |
| Clustered slide board | 6,599 | 1,070 | 83.79% | 4.575 | 0.832 |
| Spread slide board | 15,043 | 2,183 | 85.49% | 10.081 | 1.594 |
| Diagonal slide board | 15,487 | 3,658 |76.38% | 10.435 | 2.546 |


Alpha-Beta reduced evaluations in every depth 3 case. The amount depended on legal moves, terminal states, and how quickly the move ordering established useful bounds.

Elapsed times include subprocess startup and exit. They are individual measurements rather than averages.

# Theoretical vs. Empirical Complexity
let b represent the branching factor and m the search depth.

Minimax has the time complexity O(b^m). Alpha-Beta has the same worst case complexity, but with ideal move ordering its best case complexity is O(b^(m/2)).

On the empty board, the number of legal destinations decreases after each drop. Minimax therefore evaluates:

| Depth | Calcualtion | Evaluations |
| --- | --- | ---: |
| 1 | 36 | 36 |
| 2 | 36x35 | 1,260 |
| 3 | 36x35x34 | 42,840 |

These counts illistrate the rapid growth expected from unpruned search. Across all benchmark positions, Minimax evaluations increased from 11,122 at depth 2 to 310,414 at depth 3. Alpha-Beta increased from 3,321 to 43,701.

Pruning substantially slowed the growth in evaluated states, but the implementation is not guarenteed to achieve the ideal Alpha-Beta bound. Required numerical move ordering does not necessairly examine the strongest moves first. The branching factor also varies between positions and game phases.

## Cyclic Slide Paths
During the slide phase, pieces can move away and later return to earlier positions. Different move sequences can therfore reach the same state.

The search does not cache previously evaluated states, so repeated positions are searched again. This creates redundant work and becomes a larger bottleneck as depth increases.

The depth limit gaurantees that each individual search terminates, even when a path repeats positions. It does not prevent an entire game from continuing indefinitely through repeated moves. Preventing such game level loops would require a repetition or turn limit rule.


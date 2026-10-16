#Name: Jared Kelly
#Prof: Dr.Schwesinger
#Date: 10/6/2026
#Purpose: benchmakrs

import csv
import subprocess
import sys
import time
from pathlib import Path

from main import GameState

#Name: get_cases
#Param: none
#Return: list of case names and input state strings
#Purpose: provide positions for benchmakring
def get_cases():
    return [
            ("drop_empty", "B 0 0 0 0 0 0 0 0 0 0"),
            ("drop_one", "R 0 0 0 0 15 0 0 0 0 0"),
            ("drop_two", "B 0 0 0 0 15 0 0 0 0 22"),
            ("drop_three", "R 0 0 0 8 15 0 0 0 0 22"),
            ("drop_four", "B 0 0 0 8 15 0 0 0 22 29"),
            ("drop_late", "B 0 1 3 15 20 0 6 12 26 34"),

            #positions from our matches where Black threatens two line endings
            ("drop_diagonal_threat", "R 0 0 8 15 22 0 0 0 11 16"),
            ("drop_vertical_threat", "R 0 9 15 16 21 0 0 10 17 22"),

            ("slide_clustered", "B 1 3 5 13 15 8 10 12 20 22"),
            ("slide_spread", "R 1 6 14 25 34 3 10 18 27 36"),
            ("slide_diagonal", "B 2 9 16 25 33 5 12 20 28 35"),
            ("slide_edges", "R 3 8 17 26 31 6 13 22 29 36"),
            ("slide_black_threat", "B 1 2 3 10 30 6 12 20 27 35"),
            ("slide_red_threat", "R 6 12 20 27 35 1 2 3 10 30")
        ]

#Name: validate_output
#Param: result-completed subprocess containing output and exit status
#   state-input game state, algorithm-requested search, depth-search depth
#Return: metrics row and selected move
#Purpose: check output formatting and metrics
def validate_output(result, state, algorithm, depth):
    if result.returncode != 0:
        raise ValueError(f"Program exited with status {result.returncode}")

    move_lines = result.stdout.splitlines()
    metric_lines = result.stderr.splitlines()

    if len(move_lines) != 1 or len(metric_lines) != 1:
        raise ValueError("Expected one move line and one metrics line")

    move_parts = move_lines[0].split()

    if len(move_parts) != 2:
        raise ValueError("Move must contain two integers")

    move = tuple(int(part) for part in move_parts)
    if move not in state.get_moves():
        raise ValueError("Program returned an illegal move")

    row = next(csv.reader(metric_lines))
    if len(row) != 4 or row[0] != algorithm:
        raise ValueError("Invalid metrics format or algorithm")

    nodes = int(row[1])
    explored_depth = int(row[2])
    score = float(row[3])

    if nodes < 1:
        raise ValueError("Evaluation count must be positive")

    if not 1 <= explored_depth <= depth:
        raise ValueError("Invalid explored depth")

    if not -2 <= score <= 2:
        raise ValueError("Invalid evaluation score")

    return row, move

#Name: run_case
#Param: program-path to main.py, line-input state string, algorithm-search varent
#   depth-search depth, timeout-maximum runtime
#Return: metrics row, move, time, status
#Purpose: execute a search with a timeout and validate its output
def run_case(program, line, algorithm, depth, timeout):
    state = GameState.from_line(line)
    start = time.perf_counter()

    try:
        result = subprocess.run(
                [sys.executable, str(program), algorithm, str(depth)],
                input = line + "\n",
                capture_output = True,
                text = True,
                timeout = timeout
                )
    except subprocess.TimeoutExpired:
        elapsed = time.perf_counter() - start
        return None, None, elapsed, "TIMEOUT"

    elapsed = time.perf_counter() - start

    try:
        row, move = validate_output(result, state, algorithm, depth)
    except ValueError as error:
        return None, None, elapsed, f"ERROR: {error}"

    return row, move, elapsed, "OK"

#Name: compare_results
#Param: results-successful algorithm results for one state and depth
#Return: comparison message
#Purpose: check that pruning preserves move selection
def compare_results(results):
    if len(results) != 2:
        return "Icomplete: runs did not finish successfully"

    minimax_row, minimax_move = results["minimax"]
    alphabeta_row, alphabeta_move = results["alphabeta"]

    if minimax_move != alphabeta_move:
        return "mishmatch: chosen move differ"

    if float(minimax_row[3]) != float(alphabeta_row[3]):
        return "Mismatch: move scores differ"

    minimax_nodes = int(minimax_row[1])
    alphabeta_nodes = int(alphabeta_row[1])

    if alphabeta_nodes > minimax_nodes:
        return "mismatch: alphabeta evaluated more nodes"

    reduction = 100 * (minimax_nodes - alphabeta_nodes) / minimax_nodes
    return f"match: evaluation reduction = {reduction:.2f}%"

#Name: benchmark_case
#Param: name-case lable, line-input string, depth-requested depth, program- path to main.py
#   timeout-runtime limit, writer-CSV writer for metrics, log-file for details,
#   row_number-number of csv data rows written
#Return: updated csv data row count
#Purpose: run both algorithms
def benchmark_case(name, line, depth, program, timeout, writer, log, row_number):
    results = {}

    for algorithm in ("minimax", "alphabeta"):
        row, move, elapsed, status = run_case(
                program, line, algorithm, depth, timeout
                )
        csv_row = "-"

        if row is not None:
            writer.writerow(row)
            row_number += 1
            csv_row = str(row_number)
            results[algorithm] = (row, move)

        details = (
                f"{name} depth={depth} algorithm={algorithm} "
                f"seconds={elapsed:.6f} status={status} "
                f"data_row={csv_row} move={move}"
                )

        print(details, flush = True)
        log.write(details + "\n")
        log.flush()

    comparison = compare_results(results)
    message = f"{name} depth-{depth}: {comparison}"
    print(message, flush = True)
    log.write(message + "\n")
    log.flush()

    return row_number

def main():
    directory = Path(__file__).resolve().parent
    program = directory / "main.py"
    cases = get_cases()
    max_depth = 3
    timeout = 30

    for name, line in cases:
        state = GameState.from_line(line)

        if state.get_winner() is not None or not state.get_moves():
            raise ValueError(f"Benchmark case finished: {name}")

    csv_path = directory / "benchmark.csv"
    log_path = directory / "benchmark_log.txt"

    with csv_path.open("w", newline = "") as output, log_path.open("w") as log:
        writer = csv.writer(output)
        writer.writerow([
            "algorithm",
            "nodes_evaluated",
            "max_depth",
            "chosen_move_score"
            ])

        log.write(f"Cases: {len(cases)}\n")
        log.write(f"Requested depths: 1 through {max_depth}\n")
        log.write(f"Timeout per run: {timeout} seconds\n")
        log.write("Timed out and invalid runs have no CSV data right now\n")

        row_number = 0

        for name, line in cases:
            log.write(f"\n{name}: {line}\n")

            for depth in range(1, max_depth + 1):
                row_number = benchmark_case(
                        name, line, depth, program, timeout, writer, log, row_number
                        )
                output.flush()

    print(f"\nSaved {row_number} successful metric rows to {csv_path.name}")
    print(f"Run details saved to {log_path.name}")


if __name__ == "__main__":
    main()
            

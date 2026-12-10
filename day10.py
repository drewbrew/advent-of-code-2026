"""Day 10: icy expanses"""

import heapq
from concurrent.futures import ProcessPoolExecutor, Future
from functools import partial
from math import prod
from pathlib import Path


import networkx

TEST_INPUT = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""


def parse_input(
    puzzle: str,
) -> list[
    tuple[
        networkx.Graph,
        list[tuple[int, int]],
        list[tuple[int, int]],
        set[tuple[int, int]],
    ]
]:
    result = []
    for maze in puzzle.split("\n\n"):
        grid = networkx.Graph()
        robots = []
        shelters = []
        # the inputs have vertical walls so each robot is essentially independent
        rows = list(maze.splitlines())
        for y, row in enumerate(rows):
            for x, char in enumerate(row):
                if char == "#":
                    continue
                grid.add_node((x, y))
                if char == "@":
                    robots.append((x, y))
                if char == "S":
                    shelters.append((x, y))
                for x1, y1 in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]:
                    if x1 < 0 or y1 < 0:
                        continue
                    try:
                        if rows[y1][x1] != "#":
                            grid.add_edge((x, y), (x1, y1))
                    except IndexError:
                        continue
        result.append((grid, robots, shelters))
    return result


def make_move(
    grid: networkx.graph,
    robots: list[tuple[int, int]],
    delta_x: int,
    delta_y: int,
) -> list[tuple[int, int]]:
    """move all the robots at once"""
    assert delta_x or delta_y
    result = []
    for x, y in robots:
        x1 = x + delta_x
        y1 = y + delta_y
        if grid.has_edge((x, y), (x1, y1)):
            # move possible!
            result.append((x1, y1))
        else:
            result.append((x, y))
    return result


def shortest_steps(
    grid: networkx.graph, robots: list[tuple[int, int]], shelters: list[tuple[int, int]]
) -> list[int]:
    """Return how many steps each robot needs"""
    result = []
    for start, end in zip(robots, shelters):
        result.append(networkx.shortest_path_length(grid, start, end))
    return result


def part_one(puzzle: str) -> int:
    parsed = parse_input(puzzle)
    steps = [
        sum(shortest_steps(grid, robots, shelters))
        for (grid, robots, shelters) in parsed
    ]
    print(steps)
    return prod(steps)


def run_puzzle_p2(
    grid: networkx.Graph,
    robots: list[tuple[int, int]],
    shelters: list[tuple[int, int]],
    puzzle_number: int,
):
    candidates = []
    robots_seen = {}
    heapq.heapify(candidates)
    # sort the queue based on steps taken then total distance to the end
    # so that way we can optimistically prune after each step to avoid
    # memory blowups
    heapq.heappush(
        candidates,
        (
            0,
            sum(shortest_steps(grid, robots, shelters)),
            robots,
        ),
    )
    runs = 0
    last_steps_taken = 0
    while True:
        steps_taken, _, robots = heapq.heappop(candidates)

        if robots == shelters:
            # win!
            return steps_taken
        if tuple(robots) in robots_seen:
            # have we previously been there more efficiently?
            steps_taken_previously = robots_seen[tuple(robots)]
            if steps_taken_previously <= steps_taken:
                continue
        robots_seen[tuple(robots)] = steps_taken
        if steps_taken > last_steps_taken:
            # prune to the 50k cases closest to the goal
            print(
                f"pruning {puzzle_number} from {len(candidates)} to 50k at step {steps_taken}"
            )
            candidates = candidates[:50000]
            last_steps_taken = steps_taken
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            new_robots = make_move(grid, robots, dx, dy)
            if new_robots != robots:
                heapq.heappush(
                    candidates,
                    (
                        steps_taken + 1,
                        sum(shortest_steps(grid, robots, shelters)),
                        new_robots,
                    ),
                )
        runs += 1


def part_two(puzzle: str) -> int:
    regions = parse_input(puzzle)
    results = []

    def log_result(future: Future, puzzle_number: int) -> None:
        result = future.result()
        print(f"Puzzle #{puzzle_number} returned {result}")
        results.append(result)

    with ProcessPoolExecutor(max_workers=4) as executor:

        for puzzle_number, (grid, robots, shelters) in enumerate(regions):
            future = executor.submit(
                run_puzzle_p2,
                grid,
                robots,
                shelters,
                puzzle_number=puzzle_number,
            )
            if future.done():
                results.append(future.result())
            else:
                future.add_done_callback(
                    partial(log_result, puzzle_number=puzzle_number)
                )

    return prod(results)


def main():
    assert (calculated := part_one(TEST_INPUT)) == 48384, calculated
    puzzle = Path("day10.txt").read_text()
    print(part_one(puzzle))
    assert (calculated := part_two(TEST_INPUT)) == 16 * 34 * 21, calculated
    print(part_two(puzzle))


if __name__ == "__main__":
    main()

import heapq
from pathlib import Path
from typing import Generator

import networkx

COSTS = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

TEST_INPUTS = {
    """...#..
......
F...F.
L..7..
......
...#..""": 290521,
    """F-7
|#|
L-J""": 50104,
    """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""": 1853455,
}

PART_TWO_TEST_INPUTS = {
    """...#..
......
F...F.
L..7..
......
...#..""": 662985,
    """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""": 2663193,
}

ROUTE_UP_OPTIONS = {"|", "7", "F"}
ROUTE_DOWN_OPTIONS = {"|", "J", "L"}
ROUTE_LEFT_OPTIONS = {"-", "F", "L"}
ROUTE_RIGHT_OPTIONS = {"-", "J", "7"}


def stringify_puzzle(puzzle: list[list[str]]) -> str:
    return "\n".join("".join(line) for line in puzzle)


def print_puzzle(puzzle: list[list[str]]) -> None:
    print(stringify_puzzle(puzzle))


def build_graph_from_puzzle(puzzle: list[list[str]]) -> networkx.Graph:
    graph = networkx.Graph()
    for y, row in enumerate(puzzle):
        for x, char in enumerate(row):
            up, down, left, right = get_neighbors(puzzle, x, y)
            if char == "#":
                continue
            graph.add_node((x, y), char=char)
            match char:
                case "F":
                    if right in ROUTE_RIGHT_OPTIONS:
                        graph.add_edge((x, y), (x + 1, y))
                    if down in ROUTE_DOWN_OPTIONS:
                        graph.add_edge((x, y), (x, y + 1))
                case "L":
                    if up in ROUTE_UP_OPTIONS:
                        graph.add_edge((x, y), (x, y - 1))
                    if right in ROUTE_RIGHT_OPTIONS:
                        graph.add_edge((x, y), (x + 1, y))
                case "7":
                    if left in ROUTE_LEFT_OPTIONS:
                        graph.add_edge((x, y), (x - 1, y))
                    if down in ROUTE_DOWN_OPTIONS:
                        graph.add_edge((x, y), (x, y + 1))
                case "J":
                    if up in ROUTE_UP_OPTIONS:
                        graph.add_edge((x, y), (x, y - 1))
                    if left in ROUTE_LEFT_OPTIONS:
                        graph.add_edge((x, y), (x - 1, y))
                case "-":
                    if left in ROUTE_LEFT_OPTIONS:
                        graph.add_edge((x, y), (x - 1, y))
                    if right in ROUTE_RIGHT_OPTIONS:
                        graph.add_edge((x, y), (x + 1, y))
                case "|":
                    if up in ROUTE_UP_OPTIONS:
                        graph.add_edge((x, y), (x, y - 1))
                    if down in ROUTE_DOWN_OPTIONS:
                        graph.add_edge((x, y), (x, y + 1))
    return graph


def puzzles_equivalent(
    old_puzzle: list[list[str]], new_puzzle: list[list[str]]
) -> bool:
    return all(
        "".join(old_line) == "".join(new_line)
        for (old_line, new_line) in zip(old_puzzle, new_puzzle)
    )


def can_go_left(left: str) -> bool:
    return left in {"-", "F", "L", "."}


def cant_go_left(left: str) -> bool:
    return left in {"|", "#", "7", "J"}


def can_go_right(right: str) -> bool:
    return right in {"-", "7", "J", "."}


def cant_go_right(right: str) -> bool:
    return right in {"|", "#", "F", "L"}


def can_go_up(up: str) -> bool:
    return up in {"|", "F", "7", "."}


def cant_go_up(up: str) -> bool:
    return up in {"-", "#", "L", "J"}


def can_go_down(down: str) -> bool:
    return down in {"|", "J", "L", "."}


def cant_go_down(down: str) -> bool:
    return down in {"-", "7", "F", "#"}


def valid_neighbors(  # noqa: C901
    *,
    up: str,
    down: str,
    left: str,
    right: str,
) -> str:
    neighbors = []
    if can_go_up(up):
        if can_go_right(right):
            neighbors.append("L")
        if can_go_left(left):
            neighbors.append("J")
        if can_go_down(down):
            neighbors.append("|")
    if can_go_right(right):
        if can_go_left(left):
            neighbors.append("-")
        if can_go_down(down):
            neighbors.append("F")
    if can_go_down(down):
        if can_go_left(left):
            neighbors.append("7")
    if neighbors and len(neighbors) > 1:
        possibly_unusable = {"#", "."}
        # we have a T situation
        if left in ROUTE_LEFT_OPTIONS:
            if right in ROUTE_RIGHT_OPTIONS:
                if down in possibly_unusable or cant_go_down(down):
                    if up in possibly_unusable or cant_go_up(up):
                        return "-"
            if up in ROUTE_UP_OPTIONS:
                if right in possibly_unusable or cant_go_right(right):
                    if down in possibly_unusable or cant_go_down(down):
                        return "J"
            if down in ROUTE_DOWN_OPTIONS:
                if up in possibly_unusable or cant_go_up(up):
                    if right in possibly_unusable or cant_go_right(right):
                        return "7"
        if right in ROUTE_RIGHT_OPTIONS:
            if up in ROUTE_UP_OPTIONS:
                if left in possibly_unusable or cant_go_left(left):
                    if down in possibly_unusable or cant_go_down(down):
                        return "L"
            if down in ROUTE_DOWN_OPTIONS:
                if left in possibly_unusable or cant_go_left(left):
                    if up in possibly_unusable or cant_go_up(up):
                        return "F"
        if up in ROUTE_UP_OPTIONS:
            if down in ROUTE_DOWN_OPTIONS:
                if left in possibly_unusable or cant_go_left(left):
                    if right in possibly_unusable or cant_go_right(right):
                        return "|"
    return "".join(neighbors) or "."


def circuits(
    puzzle: list[list[str]] | networkx.Graph,
) -> Generator[list[int], None, None]:
    if isinstance(puzzle, networkx.Graph):
        graph = puzzle
    else:
        graph = build_graph_from_puzzle(puzzle)
    return networkx.simple_cycles(graph)


def addition_would_force_loop(
    puzzle: list[list[str]],
    x: int,
    y: int,
) -> bool:
    """Would adding this character in at this point cause a loop?"""
    prospective_character = puzzle[y][x]
    deltas = {
        "-": [(1, 0), (-1, 0)],
        "|": [(0, 1), (0, -1)],
        "7": [(0, 1), (-1, 0)],
        "F": [(0, 1), (1, 0)],
        "J": [(-1, 0), (0, -1)],
        "L": [(1, 0), (0, -1)],
    }[prospective_character]
    if x == 0 or y == 0:
        # skip
        return not puzzle_is_workable(puzzle)
    try:
        possible_neighbors = [
            ((x + dx, y + dy), puzzle[(y + dy)][(x + dx)]) for (dx, dy) in deltas
        ]
    except IndexError:
        return not puzzle_is_workable(puzzle)
    dot_found = False
    real_x, real_y = (-1, -1)
    for (x1, y1), neighbor in possible_neighbors:
        if neighbor == ".":
            if dot_found:
                # we have more than one dot. bail
                return not puzzle_is_workable(puzzle)
            dot_found = True
            real_x = x1
            real_y = y1
    if not dot_found:
        # everything is bounded?
        # almost certainly unworkable
        return not puzzle_is_workable(puzzle)
    delta_x = real_x - x
    delta_y = real_y - y
    # now find THAT node's neighbors
    up, down, left, right = get_neighbors(puzzle, real_x, real_y)
    route_up_possible = up in ROUTE_UP_OPTIONS and (real_x, real_y - 1) != (x, y)
    route_left_possible = left in ROUTE_LEFT_OPTIONS and (real_x - 1, real_y) != (x, y)
    route_right_possible = right in ROUTE_RIGHT_OPTIONS and (real_x + 1, real_y) != (
        x,
        y,
    )
    route_down_possible = down in ROUTE_DOWN_OPTIONS and (real_x, real_y + 1) != (x, y)
    if (
        route_right_possible
        + route_left_possible
        + route_up_possible
        + route_down_possible
        == 1
    ):
        # we have a force
        # place it and see if it would cause a loop
        if route_down_possible:
            match (delta_x, delta_y):
                case (1, 0):
                    # came in from the left, going down
                    new_char = "7"
                case (-1, 0):
                    # came in from the right, going down
                    new_char = "F"
                case (0, 1):
                    new_char = "|"
                case (0, -1):
                    # came in from above, going down
                    new_char = "|"
        if route_up_possible:
            match (delta_x, delta_y):
                case (1, 0):
                    # came in from the left, going up
                    new_char = "J"
                case (-1, 0):
                    # came in from the right
                    new_char = "L"
                case (0, 1):
                    new_char = "|"
                case (0, -1):
                    new_char = "|"
        if route_right_possible:
            match (delta_x, delta_y):
                case (1, 0):
                    # came in from the left, going right
                    new_char = "-"
                case (-1, 0):
                    # in from the right
                    new_char = "-"
                case (0, 1):
                    # from below
                    new_char = "F"
                case (0, -1):
                    # from above
                    new_char = "L"
        if route_left_possible:
            match (delta_x, delta_y):
                case (1, 0):
                    # came in from the left, going left
                    new_char = "-"
                case (-1, 0):
                    # from the right
                    new_char = "-"
                case (0, 1):
                    # from below
                    new_char = "7"
                case (0, -1):
                    # from above
                    new_char = "J"
        assert puzzle[real_y][real_x] == "."
        puzzle[real_y][real_x] = new_char
        valid = puzzle_is_workable(puzzle)
        puzzle[real_y][real_x] = "."
        return not valid

    return False


def puzzle_is_workable(puzzle: list[list[str]] | networkx.Graph) -> bool:
    if isinstance(puzzle, networkx.Graph):
        graph = puzzle
    else:
        graph = build_graph_from_puzzle(puzzle)
    dot_found = any(graph.nodes[node]["char"] == "." for node in graph.nodes)
    for y, row in enumerate(puzzle):
        for x, char in enumerate(row):
            if char == ".":
                dot_found = True
            up, down, left, right = get_neighbors(puzzle, x, y)
            if char == "7" and (cant_go_left(left) or cant_go_down(down)):
                return False
            if char == "J" and (cant_go_left(left) or cant_go_up(up)):
                return False
            if char == "-" and (cant_go_left(left) or cant_go_right(right)):
                return False
            if char == "F" and (cant_go_right(right) or cant_go_down(down)):
                return False
            if char == "L" and (cant_go_right(right) or cant_go_up(up)):
                return False
            if char == "|" and (cant_go_up(up) or cant_go_down(down)):
                return False
    circuits_found = circuits(graph)
    if dot_found:
        if any(circuits_found):
            # we haven't completed the puzzle yet
            return False
    else:
        circuit_count = 0
        string_version = stringify_puzzle(puzzle).replace("\n", "")
        wall_count = string_version.count("#")
        expected_length = len(string_version) - wall_count
        for circuit in circuits_found:
            if len(circuit) < expected_length:
                return False
            circuit_count += 1
            if circuit_count > 1:
                # we don't need to exhaust the generator;
                # only having more than one is enough
                return False
    return True


def clone_puzzle(puzzle: list[list[str]]) -> list[list[str]]:
    return [list(line) for line in puzzle]


def take_a_guess(  # noqa: C901
    puzzle: list[list[str]],
    dots: list[tuple[int, int]],
    skip_coordinates: list[tuple[int, int]],
) -> tuple[list[list[list[str]]], list[tuple[int, int]]]:
    """Find a location with at least one trace coming into it, then fill in possibilities"""
    candidates = []
    for x, y in set(dots).difference(skip_coordinates):
        if puzzle[y][x] != ".":
            dots.remove((x, y))
            continue
        up, down, left, right = get_neighbors(puzzle, x, y)
        # valid_directions = {
        #     "right": can_go_right(right),
        #     "left": can_go_left(left),
        #     "down": can_go_down(down),
        #     "up": can_go_up(up),
        # }
        # confirmed_neighbors = {
        #     "right": valid_directions["right"] and right != ".",
        #     "left": valid_directions["left"] and left != ".",
        #     "up": valid_directions["up"] and up != ".",
        #     "down": valid_directions["down"] and down != ".",
        # }
        # confirmed_neighbor_count = sum(confirmed_neighbors.values())
        # if confirmed_neighbor_count == 2:
        #     raise ValueError("this should have already been solved")
        # if confirmed_neighbor_count == 1:
        #     direction = [key for (key, val) in confirmed_neighbors.items() if val][
        #         0
        #     ]
        #     valid_destinations = [
        #         key
        #         for (key, val) in valid_directions.items()
        #         if val and key != direction
        #     ]
        #     if len(valid_destinations) >= 2:
        #         # ok, we know we have one definite path and several other optional paths

        if can_go_right(right):
            if can_go_down(down):
                new_puzzle = clone_puzzle(puzzle)
                new_puzzle[y][x] = "F"
                if not addition_would_force_loop(new_puzzle, x, y):
                    candidates.append(new_puzzle)
            if can_go_up(up):
                new_puzzle = clone_puzzle(puzzle)
                new_puzzle[y][x] = "L"
                if not addition_would_force_loop(new_puzzle, x, y):
                    candidates.append(new_puzzle)
            if can_go_left(left):
                new_puzzle = clone_puzzle(puzzle)
                new_puzzle[y][x] = "-"
                if not addition_would_force_loop(new_puzzle, x, y):
                    candidates.append(new_puzzle)
        if can_go_left(left):
            if can_go_up(up):
                new_puzzle = clone_puzzle(puzzle)
                new_puzzle[y][x] = "7"
                if not addition_would_force_loop(new_puzzle, x, y):
                    candidates.append(new_puzzle)
            if can_go_down(down):
                new_puzzle = clone_puzzle(puzzle)
                new_puzzle[y][x] = "J"
                if not addition_would_force_loop(new_puzzle, x, y):
                    candidates.append(new_puzzle)
        if can_go_up(up) and can_go_down(down):
            new_puzzle = clone_puzzle(puzzle)
            new_puzzle[y][x] = "|"
            if not addition_would_force_loop(new_puzzle, x, y):
                candidates.append(new_puzzle)
        if candidates:
            return candidates, skip_coordinates + [(x, y)]
    # no valid options
    return [], skip_coordinates


def get_neighbors(puzzle: list[list[str]], x: int, y: int) -> tuple[str, str, str, str]:
    up = left = down = right = "."
    if y == 0:
        up = "#"
    else:
        try:
            up = puzzle[y - 1][x]
        except IndexError:
            up = "#"
    try:
        down = puzzle[y + 1][x]
    except IndexError:
        down = "#"
    if x == 0:
        left = "#"
    else:
        try:
            left = puzzle[y][x - 1]
        except IndexError:
            left = "#"
    try:
        right = puzzle[y][x + 1]
    except IndexError:
        right = "#"
    return up, down, left, right


def infer_shapes(puzzle: list[list[str]]) -> list[list[str]]:  # noqa: C901
    """Take one round of inferring what can go there"""
    new_puzzle = [[] for _ in puzzle]
    for y, row in enumerate(puzzle):
        for x, char in enumerate(row):
            if char != ".":
                # already known
                new_puzzle[y].append(char)
                continue
            up, down, left, right = get_neighbors(puzzle, x, y)
            options = valid_neighbors(up=up, down=down, left=left, right=right)
            if len(options) == 1:
                new_puzzle[y].append(options[0])
            else:
                new_puzzle[y].append(".")

    return new_puzzle


def print_cost(puzzle: list[list[str]]) -> int:
    result = 0
    for y, row in enumerate(puzzle):
        for x, char in enumerate(row):
            base_cost = COSTS.get(char, 0)
            result += base_cost * (1 + y + (1000 * x))
    return result


def part_one(raw_puzzle: str) -> tuple[int, list[list[str]]]:
    lines = raw_puzzle.splitlines()
    puzzle = [[char for char in line] for line in lines]
    while True:
        new_puzzle = infer_shapes(puzzle)
        if puzzles_equivalent(puzzle, new_puzzle):
            break
        puzzle = new_puzzle
    return print_cost(new_puzzle), new_puzzle


def run_iteration(
    puzzle: list[list[str]],
    candidate_coordinates_skipped: list[tuple[int, int]],
    internal_dots: list[tuple[int, int]],
    puzzles_seen: set[tuple[str, tuple[tuple[int, int], ...]]],
    debug_by_print: bool = False,
) -> tuple[list[list[str]], list[tuple[int, int]], list[tuple[int, int]]]:
    results = []
    if (
        (string_version := stringify_puzzle(puzzle)),
        tuple(candidate_coordinates_skipped),
    ) in puzzles_seen:
        return []
    else:
        puzzles_seen.add(
            (
                string_version,
                tuple(candidate_coordinates_skipped),
            )
        )
        if "." in string_version and len(
            candidate_coordinates_skipped
        ) >= string_version.count("."):
            return []
        if not puzzle_is_workable(puzzle):
            return []
        if "." not in string_version:
            if debug_by_print:
                print("\nend")
            print_puzzle(puzzle)
            # DONE!
            raise ResultFound(print_cost(puzzle))
        # run through part 1 as many times as possible on this candidate
        while True:
            new_puzzle = infer_shapes(puzzle)
            if puzzles_equivalent(puzzle, new_puzzle):
                break
            puzzle = new_puzzle
        # then pick our first valid spot
        new_candidates, coordinates_skipped = take_a_guess(
            puzzle,
            internal_dots,
            candidate_coordinates_skipped,
        )
        # retry, skipping where we just were, just in case
        results.append(
            (
                puzzle,
                coordinates_skipped,
                internal_dots[:],
            ),
        )
        if new_candidates:
            internal_dots.remove(coordinates_skipped[-1])
        for new_candidate in new_candidates:
            # add, starting again in the top left
            results.append(
                (
                    new_candidate,
                    [],
                    internal_dots[:],
                ),
            )
    return results


def part_two(raw_puzzle: str) -> int:
    debug_by_print = raw_puzzle not in PART_TWO_TEST_INPUTS
    part_one_result = part_one(raw_puzzle)[1]
    dots = sorted(
        (x, y)
        for y, row in enumerate(part_one_result)
        for x, char in enumerate(row)
        if char == "."
    )
    print("starting!")
    print_puzzle(part_one_result)
    puzzles_seen = set()
    candidates = []
    coordinates_skipped = []
    heapq.heapify(candidates)
    # sort by the skip counter so that way we take
    # it from the top every time we get a new candidate
    heapq.heappush(
        candidates,
        (
            part_one_result,
            coordinates_skipped,
            dots,
        ),
    )
    steps_run = 0
    while True:
        if debug_by_print:
            print(steps_run, "\t", len(candidates), " " * 10, end="\r")
        elif steps_run % 100 == 0:
            print(steps_run, "\t", len(candidates), end="\r")
        steps_run += 1
        try:
            (
                puzzle,
                candidate_coordinates_skipped,
                internal_dots,
            ) = heapq.heappop(candidates)
        except IndexError:
            raise ValueError("out of solutions")
        try:
            for result in run_iteration(
                puzzle,
                candidate_coordinates_skipped,
                internal_dots,
                puzzles_seen,
                debug_by_print,
            ):
                heapq.heappush(candidates, result)
        except ResultFound as exc:
            return int(str(exc))


class ResultFound(Exception):
    pass


def main():
    for test_input, cost in TEST_INPUTS.items():
        assert (calculated := part_one(test_input)[0]) == cost, (calculated, cost)
    puzzle = Path("day09.txt").read_text()
    print(part_one(puzzle)[0])
    for test_input, cost in PART_TWO_TEST_INPUTS.items():
        print("part two test")
        assert (calculated := part_two(test_input)) == cost, (calculated, cost)
    print("part two real")
    print(part_two(puzzle))


assert (n := valid_neighbors(up="-", left="L", right=".", down=".")) == "-F7", n
assert (n := valid_neighbors(up="F", left="|", right=".", down="L")) == "|", n
assert (n := valid_neighbors(up="|", right="J", left=".", down="-")) == "L", n
assert not puzzle_is_workable(
    [
        ["F", "-", "7", "#", "F", "7"],
        ["L", "-", "J", "F", "J", "|"],
        ["F", "-", "-", "J", "F", "J"],
        ["L", "7", "F", "7", "L", "7"],
        ["F", "J", "|", "L", "7", "|"],
        ["L", "-", "J", "#", "L", "J"],
    ],
)


if __name__ == "__main__":
    main()

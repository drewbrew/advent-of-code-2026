from pathlib import Path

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
ROUTE_UP_OPTIONS = {"|", "7", "F"}
ROUTE_DOWN_OPTIONS = {"|", "J", "L"}
ROUTE_LEFT_OPTIONS = {"-", "F", "L"}
ROUTE_RIGHT_OPTIONS = {"-", "J", "7"}


def print_puzzle(puzzle: list[list[str]]) -> None:
    for line in puzzle:
        print("".join(line))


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


def valid_neighbors(
    *,
    up: str,
    down: str,
    left: str,
    right: str,
) -> str:  # noqa: C901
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
            print("left")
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


def infer_shapes(puzzle: list[list[str]]) -> list[list[str]]:  # noqa: C901
    """Take one round of inferring what can go there"""
    new_puzzle = [[] for _ in puzzle]
    for y, row in enumerate(puzzle):
        for x, char in enumerate(row):
            if char != ".":
                # already known
                new_puzzle[y].append(char)
                continue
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
            options = valid_neighbors(up=up, down=down, left=left, right=right)
            if len(options) == 1:
                new_puzzle[y].append(options[0])
            else:
                if options != ".":
                    print(x, y, up, down, left, right, options)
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
        print_puzzle(new_puzzle)
        print("---")
        if puzzles_equivalent(puzzle, new_puzzle):
            print("done!")
            break
        puzzle = new_puzzle
    return print_cost(new_puzzle), new_puzzle


def main():
    for test_input, cost in TEST_INPUTS.items():
        assert (calculated := part_one(test_input)[0]) == cost, (calculated, cost)
    puzzle = Path("day09.txt").read_text()
    print(part_one(puzzle)[0])


assert (n := valid_neighbors(up="-", left="L", right=".", down=".")) == "-F7", n
assert (n := valid_neighbors(up="F", left="|", right=".", down="L")) == "|", n
assert (n := valid_neighbors(up="|", right="J", left=".", down="-")) == "L", n


if __name__ == "__main__":
    main()

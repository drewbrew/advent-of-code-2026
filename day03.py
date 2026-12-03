from pathlib import Path

TEST_INPUTS = {
    """#...#
.....
.....
.....
#...#""": 1,
    """#.###
.##.#
##.##
.#.#.
.##.#""": 1,
    """#...#
.....
..#.#
.....
#.#.#""": 2,
    """#.#.#
.....
#.#.#
.....
#.#.#""": 5,
    """#####
#####
#####
#####
#####""": 30,
}

PART_TWO_TEST_INPUTS = {
    """.#...
....#
.....
#....
...#.""": 1,
    """..#..
.....
#...#
.....
..#..
""": 1,
    """..#....
....#..
.#....#
...#...
#....#.
..#....
....#..""": 6,
    """#.###
.##.#
##.##
.#.#.
.##.#""": 5,
    """#######
#######
#######
#######
#######
#######
#######""": 196,
}


def parse_input(puzzle: str) -> set[tuple[int, int]]:
    grid = set()
    for y, row in enumerate(puzzle.splitlines()):
        for x, char in enumerate(row):
            if char == "#":
                grid.add((x, y))
    return grid


def part_one(puzzle: str) -> int:
    grid = parse_input(puzzle)
    max_x = max(x for x, _ in grid)
    max_y = max(y for _, y in grid)
    high_end = max(max_x, max_y) + 1
    count = 0
    for x, y in grid:
        for delta in range(1, high_end - x):
            square = {
                (x + delta, y + delta),
                (x, y + delta),
                (x + delta, y),
                (x, y),
            }
            if square.issubset(grid):
                count += 1
    return count


def part_two(puzzle: str) -> int:
    grid = parse_input(puzzle)
    max_x = max(x for x, _ in grid)
    max_y = max(y for _, y in grid)
    high_end = max(max_x, max_y) + 1
    count = 0
    squares_seen = set()
    for x, y in sorted(grid):
        # special case: a block of 4
        square = {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}
        if square.issubset(grid):
            squares_seen.add(frozenset(square))
            count += 1

        for square_size in range(2, high_end):
            for rotation in range(square_size):
                square = {
                    (x, y),
                    # right first -> move left and down by rotation
                    (x + square_size - rotation, y + rotation),
                    # then down -> move left by rotation and up by rotation
                    (x - rotation, y + square_size - rotation),
                    # then bottom right -> start with bottom left and move the
                    # same offset (x - rotation again, y + rotation)
                    (x - rotation + square_size - rotation, y + square_size),
                }

                if square in squares_seen:
                    continue
                if square.issubset(grid):
                    count += 1
                    squares_seen.add(frozenset(square))
    return count


def main():
    for puzzle, expected_result in TEST_INPUTS.items():
        assert (calculated := part_one(puzzle)) == expected_result, (
            calculated,
            expected_result,
            puzzle,
        )
    puzzle = Path("day03.txt").read_text()
    print(part_one(puzzle))
    for test_puzzle, expected_result in PART_TWO_TEST_INPUTS.items():
        assert (calculated := part_two(test_puzzle)) == expected_result, (
            calculated,
            expected_result,
            test_puzzle,
        )
    print(part_two(puzzle))


if __name__ == "__main__":
    main()

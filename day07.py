"""Day 7: lava flows"""

from pathlib import Path

import z3

TEST_INPUT = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""

GridType = dict[str, tuple[z3.ArithRef, z3.ArithRef]]


def parse_input(puzzle: str) -> tuple[z3.Solver, GridType]:
    solver = z3.Solver()
    grid: dict[str, tuple[z3.ArithRef, z3.ArithRef]] = {}
    for line in puzzle.splitlines():
        if "is at" in line:
            item, *_, coordinates = line.split()
            x, y = (int(i) for i in coordinates.split(","))
            location = add_to_grid_if_needed(grid, item)
            solver.add(location[0] == x)
            solver.add(location[1] == y)
        elif "between" in line:
            item, *_, first, _, second = line.split()
            item_loc = add_to_grid_if_needed(grid, item)
            first_loc = add_to_grid_if_needed(grid, first)
            second_loc = add_to_grid_if_needed(grid, second)
            solver.add(item_loc[0] == ((first_loc[0] + second_loc[0]) / 2))
            solver.add(item_loc[1] == ((first_loc[1] + second_loc[1]) / 2))
        else:
            assert "is +" in line or "is -" in line
            item, _, offset, _, target = line.split()
            raw_x, raw_y = offset.split(",")
            if raw_x.startswith("+"):
                x = int(raw_x[1:])
            else:
                x = int(raw_x)
            if raw_y.startswith("+"):
                y = int(raw_y[1:])
            else:
                y = int(raw_y)
            item_loc = add_to_grid_if_needed(grid, item)
            target_loc = add_to_grid_if_needed(grid, target)
            solver.add(item_loc[0] == (target_loc[0] + x))
            solver.add(item_loc[1] == (target_loc[1] + y))
    assert solver.check() == z3.sat
    return solver, grid


def add_to_grid_if_needed(
    grid: dict[str, tuple[z3.ArithRef, z3.ArithRef]], node: str
) -> tuple[z3.ArithRef, z3.ArithRef]:
    try:
        return grid[node]
    except KeyError:
        grid[node] = (z3.Real(f"{node}_x"), z3.Real(f"{node}_y"))
    return grid[node]


def part_one(puzzle: str, target: str = "SHOVEL") -> tuple[int, int]:
    solver, grid = parse_input(puzzle)
    model = solver.model()
    x_x, x_y = grid[target]
    return model.evaluate(x_x), model.evaluate(x_y)


def part_two(puzzle: str) -> tuple[int, int]:
    return part_one(puzzle, "X")


def main():
    assert (calculated := part_one(TEST_INPUT)) == (10185, 13797), calculated
    puzzle = Path("day07.txt").read_text()
    x, y = part_one(puzzle)
    print(f"{x},{y}")
    x, y = part_two(puzzle)
    print(f"{x},{y}")


if __name__ == "__main__":
    main()

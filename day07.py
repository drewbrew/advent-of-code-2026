"""Day 7: lava flows"""

from pathlib import Path
from typing import Literal

import z3

TEST_INPUT = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""

GridType = dict[str, tuple[int, int]]
UnknownsType = dict[
    str, list[tuple[Literal["half", "relative"], str, str | tuple[int, int]]]
]


def resolve_halfway(
    grid: GridType,
    first: str,
    second: str,
) -> tuple[int, int]:
    x1, y1 = grid[first]
    x2, y2 = grid[second]
    delta_x = x2 - x1
    delta_y = y2 - y1
    return (x1 + (delta_x // 2)), (y1 + (delta_y // 2))


def resolve_relative(grid: GridType, delta_x: int, delta_y: int, target: str):
    x, y = grid[target]
    return x + delta_x, y + delta_y


def resolve_unknown_items(
    grid: GridType,
    relative_notes: UnknownsType,
) -> None:
    last_unknown = -1
    while relative_notes and last_unknown != sum(
        len(notes) for notes in relative_notes
    ):
        last_unknown = sum(len(notes) for notes in relative_notes)
        for item, notes in list(relative_notes.items()):
            if not notes:
                del relative_notes[item]
                continue
            for relation_type, other_node, node_or_offset in notes[:]:
                match relation_type:
                    case "half":
                        try:
                            grid[item] = resolve_halfway(
                                grid,
                                other_node,
                                node_or_offset,
                            )
                        except KeyError:
                            pass
                        else:
                            notes.remove(
                                (relation_type, other_node, node_or_offset),
                            )
                    case "relative":
                        x, y = node_or_offset
                        try:
                            grid[item] = resolve_relative(
                                grid,
                                x,
                                y,
                                other_node,
                            )
                        except KeyError:
                            pass
                        else:
                            notes.remove(
                                (relation_type, other_node, node_or_offset),
                            )
                    case "_":
                        raise ValueError(
                            f"Unknown relative entry {relation_type},"
                            f" {other_node}, {node_or_offset}"
                        )
            if not relative_notes[item]:
                del relative_notes[item]


def parse_input(puzzle: str) -> tuple[GridType, UnknownsType]:
    grid = {}
    relative_notes = {}
    for line in puzzle.splitlines():
        if "is at" in line:
            item, *_, coordinates = line.split()
            x, y = (int(i) for i in coordinates.split(","))
            grid[item] = x, y
        elif "is between" in line:
            item, *_, first, _, second = line.split()
            try:
                grid[item] = resolve_halfway(grid, first, second)
            except KeyError:
                try:
                    relative_notes[item].append(("half", first, second))
                except KeyError:
                    relative_notes[item] = [("half", first, second)]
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
            try:
                grid[item] = resolve_relative(grid, x, y, target)
            except KeyError:
                try:
                    relative_notes[item].append(("relative", target, (x, y)))
                except KeyError:
                    relative_notes[item] = [("relative", target, (x, y))]

    resolve_unknown_items(grid, relative_notes)
    return grid, relative_notes


def part_one(puzzle: str) -> int:
    grid = parse_input(puzzle)[0]
    return grid["SHOVEL"]


def add_to_grid_if_needed(
    grid: dict[str, tuple[z3.ArithRef, z3.ArithRef]], node: str
) -> tuple[z3.ArithRef, z3.ArithRef]:
    try:
        return grid[node]
    except KeyError:
        grid[node] = (z3.Real(f"{node}_x"), z3.Real(f"{node}_y"))
    return grid[node]


def part_two(puzzle: str) -> int:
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
    assert solver.check() == z3.sat, "solution not found"
    model = solver.model()
    x_x, x_y = grid["X"]
    return model.evaluate(x_x), model.evaluate(x_y)


def main():
    assert (calculated := part_one(TEST_INPUT)) == (10185, 13797), calculated
    puzzle = Path("day07.txt").read_text()
    x, y = part_one(puzzle)
    print(f"{x},{y}")
    x, y = part_two(puzzle)
    print(f"{x},{y}")


if __name__ == "__main__":
    main()

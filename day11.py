from functools import cache
from pathlib import Path

TEST_INPUT = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""


def run_single_instruction(instruction: str, start: int) -> int:
    try:
        instruction, condition = instruction.split(" if ")
    except TypeError, ValueError:
        instruction = instruction
        condition = ""
    if condition:
        acc, sign, value = condition.split()
        assert acc == "acc"
        value = int(value)
        match sign:
            case ">":
                if start <= value:
                    return start
            case "<":
                if start >= value:
                    return start
            case "_":
                raise ValueError(f"invalid instruction {instruction}")
    operand1, plus_minus, operand2 = instruction.split(" = ")[1].split()
    match plus_minus:
        case "+":
            assert operand1 == "acc"
            start += int(operand2)
        case "-":
            assert operand2 == "acc"
            start = int(operand1) - start
    return start


def run_instructions(instructions: list[str], start: int) -> int:
    for line in instructions:
        start = run_single_instruction(line, start)
    return start


def run_instruction_on_interval(line: str, low: int, high: int) -> tuple[int, int]:
    operand1, operator, operand2 = line.split()
    if operator == "+":
        assert operand1 == "acc"
        value = int(operand2)
        return low + value, high + value
    if operator == "-":
        assert operand2 == "acc"
        value = int(operand1)
        return value - high, value - low
    raise ValueError("Invalid math")


@cache
def solve_interval(
    instructions: tuple[str], line_number: int, low: int, high: int
) -> int:
    if low > high:
        return 0

    if line_number == len(instructions):
        return low <= 2026 and high >= 2026

    line = instructions[line_number].replace("acc = ", "")
    if " if " not in line:
        return solve_interval(
            instructions,
            line_number + 1,
            *run_instruction_on_interval(line, low, high),
        )

    instruction, condition = line.split(" if ")
    src, comparator, dest = condition.split()
    threshold = int(dest)
    assert src == "acc"
    if comparator == ">":
        if low > threshold:
            # everything ok
            return solve_interval(
                instructions,
                line_number + 1,
                *run_instruction_on_interval(instruction, low, high),
            )
        elif threshold >= high:
            # no-op
            return solve_interval(instructions, line_number + 1, low, high)
        else:
            # some of each
            return solve_interval(
                instructions,
                line_number + 1,
                low,
                threshold,
            ) + solve_interval(
                instructions,
                line_number + 1,
                *run_instruction_on_interval(instruction, threshold + 1, high),
            )
    else:
        assert comparator == "<"
        if high < threshold:
            # everything ok
            return solve_interval(
                instructions,
                line_number + 1,
                *run_instruction_on_interval(instruction, low, high),
            )
        elif threshold <= low:
            # no-op
            return solve_interval(instructions, line_number + 1, low, high)
        else:
            # some of each
            return solve_interval(
                instructions,
                line_number + 1,
                *run_instruction_on_interval(instruction, low, threshold - 1),
            ) + solve_interval(
                instructions,
                line_number + 1,
                threshold,
                high,
            )


def part_one(puzzle: str) -> int:
    return run_instructions(puzzle.splitlines(), 2026)


def part_two(puzzle: str) -> int:
    # it works out that whatever the largest number in the puzzle input is
    # also happens to be our boundary, so if we build a range from -x to x
    # and then divide and conquer, it works
    max_boundary = 0
    for line in puzzle.splitlines():
        items = line.split()
        for item in items:
            try:
                int_val = int(item)
            except ValueError:
                pass
            else:
                if abs(int_val) > max_boundary:
                    max_boundary = abs(int_val)

    return solve_interval(
        tuple(puzzle.splitlines()), 0, -1 * max_boundary, 1 * max_boundary
    )


def main():
    assert (calculated := part_one(TEST_INPUT)) == 3545, calculated
    puzzle = Path("day11.txt").read_text()
    print(part_one(puzzle))
    assert (calculated := part_two(TEST_INPUT)) == 40, calculated
    print(part_two(puzzle))


if __name__ == "__main__":
    main()

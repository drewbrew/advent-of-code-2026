from collections import Counter
from math import prod
from pathlib import Path

TEST_INPUT = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76"""


def parse_input(puzzle: str) -> list[tuple[int, int]]:
    return sorted(
        Counter(int(i.strip()) for i in puzzle.splitlines()).items(),
        key=lambda k: k[1],
    )


def part_one(numbers: list[tuple[int, int]]) -> int:
    return prod(num[0] for num in numbers[-3:])


def part_two(numbers: list[tuple[int, int]]) -> int:
    return prod(num[0] for num in numbers[:3])


def main():
    test_puzzle = parse_input(TEST_INPUT)
    test_answer = part_one(test_puzzle)
    assert test_answer == 186276, test_answer
    real_input = Path("day01.txt").read_text()
    real_puzzle = parse_input(real_input)
    print(part_one(real_puzzle))
    test_answer = part_two(test_puzzle)
    assert test_answer == 193050, test_answer
    print(part_two(real_puzzle))


if __name__ == "__main__":
    main()

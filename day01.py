from collections import Counter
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


def parse_input(puzzle: str) -> list[int]:
    return [int(i.strip()) for i in puzzle.splitlines()]


def part_one(puzzle: str) -> int:
    numbers = parse_input(puzzle=puzzle)
    counts = Counter(numbers)
    result = 1
    for number, _ in sorted(counts.items(), key=lambda k: -k[1])[:3]:
        result *= number
    return result


def part_two(puzzle: str) -> int:
    numbers = parse_input(puzzle=puzzle)
    counts = Counter(numbers)
    result = 1
    for number, _ in sorted(counts.items(), key=lambda k: k[1])[:3]:
        result *= number
    return result


def main():
    test_answer = part_one(TEST_INPUT)
    assert test_answer == 186276, test_answer
    real_input = Path("day01.txt").read_text()
    print(part_one(real_input))
    test_answer = part_two(TEST_INPUT)
    assert test_answer == 193050, test_answer
    print(part_two(real_input))


if __name__ == "__main__":
    main()

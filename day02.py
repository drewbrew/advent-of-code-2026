from collections import Counter
from itertools import permutations
from pathlib import Path

TEST_INPUTS = {
    "obbvb": 16,
    "roygbv": 11,
    "vbgyor": 30,
    "vvvvvv": 35,
    "rrrrrr": 36,
    "oooooo": 31,
    "yyyyyy": 32,
    "gggggg": 33,
    "bbbbbb": 34,
}

PART_TWO_TEST_INPUTS = {
    "rybryb": 32,
    "vrvbvg": 33,
    "groovyyoyo": 55,
    "roygbvroygbvroygbv": 103,
}

PATTERN = "roygbv"
COMPILED_PATTERN = {
    char: index for index, char in enumerate(PATTERN)
}


def part_one(puzzle: str) -> int:
    distance = 0
    offset = 0
    length = len(PATTERN)
    for instruction in puzzle:
        next_location = COMPILED_PATTERN[instruction]
        if next_location == offset:
            distance += length
        elif next_location < offset:
            distance += length - (offset - next_location)
        else:
            distance += next_location - offset
        offset = next_location
    return distance


def part_two(puzzle: str) -> int:
    counts = Counter(puzzle)
    optimal_pattern = 'rvbgyo'  # start at red and run in reverse order
    rearranged = "".join(char * counts[char] for char in optimal_pattern)
    return part_one(rearranged)


def main():
    for test_input, result in TEST_INPUTS.items():
        assert (calculated := part_one(test_input)) == result, (
            calculated,
            test_input,
            result,
        )
    real_input = Path("day02.txt").read_text().strip()
    print(part_one(real_input))
    for test_input, result in PART_TWO_TEST_INPUTS.items():
        assert (calculated := part_two(test_input)) == result, (
            calculated,
            test_input,
            result,
        )
    print(part_two(real_input))


if __name__ == "__main__":
    main()

from math import ceil, sqrt
from pathlib import Path

TEST_INPUT = """Seed: abcde
Password start: 60
Password length: 8"""


def run_password_step(previous_step: str, step_number: int) -> str:
    return previous_step + previous_step[step_number - 1 :][:step_number][::-1]


def run_password_step_part_2(previous_step: str, step_number: int, offset: int) -> str:
    return previous_step + previous_step[step_number - offset - 1 :][:step_number][::-1]


assert (calculated := run_password_step("abcde", 1)) == "abcdea", calculated
assert (calculated := run_password_step("abcdea", 2)) == "abcdeacb", calculated
assert (calculated := run_password_step("abcdeacb", 3)) == "abcdeacbedc", calculated
assert (
    calculated := run_password_step("abcdeacbedc", 4)
) == "abcdeacbedccaed", calculated
assert (
    calculated := run_password_step("abcdeacbedccaed", 5)
) == "abcdeacbedccaedebcae", calculated


def chars_to_strip(step_number: int) -> int:
    return ((step_number + 1) * step_number) // 2


def part_one(puzzle: str) -> str:
    seed_line, start_line, length_line = puzzle.splitlines()
    seed = seed_line.split(": ")[1]
    start = int(start_line.split(": ")[1])
    length = int(length_line.split(": ")[1])
    password = seed
    step = 1
    while len(password) < start + length:
        password = run_password_step(password, step)
        step += 1
    return password[start - 1 : start + length - 1]


def find_original_index(index: int, seed_length: int) -> int:
    """recursively run the inverse triangular number fomula to get the
    index from the seed where the result should draw from

    n = (1/2) * (sqrt(8x + 1) - 1), rounding up
    then use that to get the index
    """
    triangular_number = ceil((sqrt(1 + 8 * (index - seed_length + 1)) - 1) / 2)
    index = (
        triangular_number
        # yay off by one fun
        + abs(index + 1 - chars_to_strip(triangular_number) - seed_length)
        - 1
    )
    if index >= seed_length:
        # too far: recursion!
        return find_original_index(index, seed_length)
    return index


def part_two(puzzle: str) -> str:
    seed_line, start_line, length_line = puzzle.splitlines()
    seed = seed_line.split(": ")[1]
    offset = 100000000000000
    start = int(start_line.split(": ")[1]) + offset
    length = int(length_line.split(": ")[1])
    seed_length = len(seed)
    result = "".join(
        seed[find_original_index(start + index - 1, seed_length)]
        for index in range(length)
    )
    return result


def main():
    assert (result := part_one(TEST_INPUT)) == "dceacbed", result
    puzzle = Path("day08.txt").read_text()
    print(part_one(puzzle))
    assert (result := part_two(TEST_INPUT)) == "edebcaac", result
    print(part_two(puzzle))


if __name__ == "__main__":
    main()

from itertools import product
from math import ceil
from pathlib import Path

TEST_INPUT = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???"""

PART_TWO_TEST_INPUT = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r"""

OPTIONS = "roygbv"


class RepeatFailed(Exception):
    """the repeat didn't work"""


def shortest_repeat(line: str) -> int:
    chars_in_puzzle = set(line)
    if "?" in chars_in_puzzle:
        raise ValueError("unsubstituted")
    for length in range(len(chars_in_puzzle), len(line) + 1):
        substr = line[:length]
        multiplier = ceil(len(line) / len(substr))
        if (substr * multiplier)[: len(line)] == line:
            return length
    raise RepeatFailed(f"Didn't work for {line}")


def part_one(puzzle: str) -> int:
    """Find the shortest possible instruction set that fits the pattern"""
    result = 0
    is_part_two = "\n" not in puzzle
    for line in puzzle.splitlines():
        chars_in_puzzle = {char for char in line if char != "?"}
        if not chars_in_puzzle or len(chars_in_puzzle) == 1:
            # trick!
            result += 1
            continue
        if "?" not in line:
            # another trick!
            # find the shortest sequence that repeats
            result += shortest_repeat(line)
            continue
        # ok, now we have to work through this
        question_marks = sum(char == "?" for char in line)
        safety_hatch = best = 1000000000  # absurdly large number
        for candidate in product(OPTIONS, repeat=question_marks):
            index = 0
            new_chars = []
            if not set(candidate).issubset(chars_in_puzzle):
                # don't care about lines with extra characters
                continue
            for char in line:
                if char == "?":
                    new_chars.append(candidate[index])
                    index += 1
                else:
                    new_chars.append(char)
            new_str = "".join(new_chars)
            try:
                candidate_result = shortest_repeat(line=new_str)
            except RepeatFailed:
                continue
            if candidate_result < best:
                if is_part_two:
                    print(f"new best: {best}")
                best = candidate_result
        if best == safety_hatch:
            raise ValueError(f"Couldn't find a pattern for {line}?!?")
        result += best
    return result


def main():
    test_result = part_one(TEST_INPUT)
    assert test_result == 16, test_result
    puzzle = Path("day04.txt").read_text()
    print(part_one(puzzle))
    print("part two test")
    test_result = part_one(PART_TWO_TEST_INPUT.replace("\n", "").strip())
    assert test_result == 16, test_result
    print("part two real")
    print(part_one(puzzle.replace("\n", "").strip()))


if __name__ == "__main__":
    main()

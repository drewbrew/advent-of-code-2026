from itertools import cycle, batched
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


def compare_substring(candidate: str, line: str) -> bool:
    """Does the substring turn into something repeatable"""
    assert "?" not in candidate
    for offset in range(len(candidate)):
        # work our way comparing starting at each possible offset
        iterator = cycle(candidate)
        for char in line[offset:]:
            comparison = next(iterator)
            if char == "?":
                continue
            if char != comparison:
                return False
        # ok, we've gone through, so now we need to work our way back to zero
        if offset:
            line_index = offset - 1
            candidate_index = -1
            while line_index >= 0:
                comparison = candidate[candidate_index]
                char = line[line_index]
                if char != "?" and comparison != char:
                    return False
                line_index -= 1
                candidate_index -= 1
        return True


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
        # let's start from the beginning
        # since we already know we have to use at least the
        # number of distinct characters in the puzzle
        # let's start there
        length = len(chars_in_puzzle)
        safety_hatch = best = 1000000000  # absurdly large number
        offset = 0
        while offset < min(len(line), best):

            while length <= min(len(line) - offset, best):
                batches = batched(line[offset:], length)
                built = ["?"] * length
                workable = True
                for batch in batches:
                    for index, char in enumerate(batch):
                        if built[index] == "?":
                            built[index] = char
                        elif char == "?":
                            continue
                        elif built[index] != char:
                            # doesn't work!
                            workable = False
                if not workable:
                    length += 1
                    continue
                # ok, we're here
                # compare the remnant at the beginning to the built substr
                if offset:
                    remnant = line[offset::-1]
                    for index, char in remnant:
                        if built[index] != "?" and built[index] != char and char != "?":
                            workable = False
                if workable:
                    # winner
                    if length < best:
                        best = length
                length += 1
            offset += 1
        if best == safety_hatch:
            raise ValueError(f"Couldn't find a pattern for {line!r}?!?")
        result += best
    return result


def main():
    test_result = part_one(TEST_INPUT)
    assert test_result == 16, test_result
    puzzle = Path("day04.txt").read_text()
    print(part_one(puzzle))
    test_result = part_one(PART_TWO_TEST_INPUT.replace("\n", "").strip())
    assert test_result == 16, test_result
    print(part_one(puzzle.replace("\n", "").strip()))


if __name__ == "__main__":
    main()

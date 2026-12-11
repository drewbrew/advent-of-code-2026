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
            instruction, condition = instruction.split(' if ')
        except (TypeError, ValueError):
            instruction = instruction
            condition = ''
        if condition:
            acc, sign, value = condition.split()
            assert acc == 'acc'
            value = int(value)
            match sign:
                case '>':
                    if start <= value:
                        return start
                case '<':
                    if start >= value:
                        return start
                case '_':
                    raise ValueError(f'invalid instruction {instruction}')
        operand1, plus_minus, operand2 = instruction.split(' = ')[1].split()
        match plus_minus:
            case '+':
                assert operand1 == 'acc'
                start += int(operand2)
            case '-':
                assert operand2 == 'acc'
                start = int(operand1) - start
        return start


def run_instructions(instructions: list[str], start: int) -> int:
    for line in instructions:
        start = run_single_instruction(line, start)
    return start


def condense_to_ranges(numbers: set[int]) -> set[tuple[int, int]]:
    if not numbers:
        return set()

    # Sort and remove duplicates
    sorted_nums = sorted(set(numbers))
    ranges = set()
    start = prev = sorted_nums[0]

    for num in sorted_nums[1:]:
        if num == prev + 1:
            prev = num
        else:
            ranges.add((start, prev))
            start = prev = num

    # Append the final range
    ranges.add(start, prev)
    return ranges


def run_part_two_internal(instructions: list[str], target: int) -> set[tuple[int, int]]:
    ranges = {((int(-1e100), int(-1e100)), (int(1e100), int(1e100)))}
    for line in instructions:
        new_ranges = set()
        for (start, original_start), (end, original_end) in ranges:
            low = run_single_instruction(line, start)
            high = run_single_instruction(line, end)
            low, high = sorted([low, high])
            if high - low == end - start:
                # no change
                new_ranges.add((low, high))
            else:
                # we had a split!
                assert ' if ' in line
                sign, boundary = line.split()[-2:]
                boundary = int(boundary)
                if sign == '>':
                    mid_low = run_single_instruction(line, boundary)
                    mid_high = run_single_instruction(line, boundary + 1)
                    mid_low, mid_high = sorted([mid_low, mid_high])
                    assert mid_high - mid_low != 1
                    new_ranges |= {(low, mid_low), (mid_high, high)}
                elif sign == '<':
                    mid_low = run_single_instruction(line, boundary - 1)
                    mid_high = run_single_instruction(line, boundary)
                    mid_low, mid_high = sorted([mid_low, mid_high])
                    assert mid_high - mid_low != 1
                    new_ranges |= {(low, mid_low), (mid_high, high)}
        ranges = new_ranges
        new_ranges = set()
    return ranges


def reverse_engineer(instructions: list[str], target: int) -> set[tuple[int, int]]:
    starts = {target}
    for line_number, line in reversed(list(enumerate(instructions))):
        next_inputs = set()
        try:
            instruction, condition = line.split(' if ')
        except (TypeError, ValueError):
            instruction = line
            condition = ''
        if condition:
            # print('got a condition on', line)
            # add the case for the instruction being skipped
            # while pruning in advance
            next_inputs |= {old for old in starts if run_single_instruction(line, old) in starts}
            # we need to find all possible values where the accumulator
            # entering this step *and* satisfying the conditional would
            # yield any of our starts

            boundary = int(condition.split()[2])
            sign = condition.split()[1]
            operand1, plus_minus, operand2 = instruction.split(' = ')[1].split()
            match (sign, plus_minus):
                case ('>', '+'):
                    modifier = int(operand2)
                    for target in starts:
                        if target - modifier > boundary:
                            # this would've been run
                            # print('>+: adding', target - modifier)
                            next_inputs.add(target - modifier)
                case ('<', '+'):
                    modifier = int(operand2)
                    for target in starts:
                        if target - modifier < boundary:
                            # this would've been run
                            # print('<+: adding', target - modifier)
                            next_inputs.add(target - modifier)
                case (">", "-"):
                    modifier = int(operand1)
                    for target in starts:
                        if modifier - target > boundary:
                            # this would've been run
                            # print('>-: adding', modifier - target)
                            next_inputs.add(modifier - target)
                case ('<', "-"):
                    modifier = int(operand1)
                    for target in starts:
                        if modifier - target < boundary:
                            # print('<-: adding', target - modifier)
                            next_inputs.add(modifier - target)
                case _:
                    raise ValueError('bad math')
        else:
            operand1, plus_minus, operand2 = instruction.split(' = ')[1].split()
            match plus_minus:
                case '+':
                    assert operand1 == 'acc'
                    operand2 = int(operand2)
                    next_inputs |= {
                        target - operand2 for target in starts
                    }
                case '-':
                    assert operand2 == 'acc'
                    operand1 = int(operand1)
                    next_inputs |= {
                        operand1 - target for target in starts
                    }
                case _:
                    raise ValueError('unknown instruction')
        print(line_number, line, len(next_inputs))

        starts = next_inputs
        next_inputs = set()
    return starts


def part_one(puzzle: str) -> int:
    return run_instructions(puzzle.splitlines(), 2026)


def part_two(puzzle: str) -> int:
    candidates = reverse_engineer(puzzle.splitlines(), 2026)

    if TEST_INPUT == puzzle:
        assert candidates == {412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507}, sorted(candidates)
    return len(candidates)


def main():
    assert (calculated := part_one(TEST_INPUT)) == 3545, calculated
    puzzle = Path('day11.txt').read_text()
    print(part_one(puzzle))
    assert (calculated := part_two(TEST_INPUT)) == 40, calculated
    print(part_two(puzzle))


if __name__ == '__main__':
    main()

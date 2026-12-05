import heapq
from itertools import product
from pathlib import Path

TEST_INPUT = """[9] [*9] [/2] [1->9] [oct] [bksp]"""


def handle_button(current_value: int, button: str) -> int:
    result = safety_hatch(current_value, button)
    if len(str(result)) > 4:
        return current_value
    return result


def safety_hatch(current_value: int, button: str) -> int:
    if button[1:-1].isdigit():
        # append
        if current_value == 0:
            return int(button[1:-1])
        return int(str(current_value) + button[1:-1])
    if button == "[oct]":
        return int(oct(current_value)[2:])
    if button == "[bksp]":
        return int(str(current_value)[:-1] or 0)
    if button[1] == "*":
        return current_value * int(button[2:-1])
    if button[1] == "/":
        return current_value // int(button[2:-1])
    if "->" in button:
        old, new = button[1:-1].split("->")
        return int(str(current_value).replace(old, new))
    raise ValueError(f"Unknown button {button}")


def part_one(puzzle: str) -> int:
    buttons = puzzle.split()
    results = {0}
    for button in buttons:
        results.add(handle_button(0, button))
    for button1, button2 in product(buttons, repeat=2):
        start = 0
        start = handle_button(start, button1)
        start = handle_button(start, button2)
        results.add(start)
    for button1, button2, button3 in product(buttons, repeat=3):
        results.add(
            handle_button(handle_button(handle_button(0, button1), button2), button3)
        )
    return sum(results)


def part_two(puzzle: str) -> int:
    buttons = puzzle.split()
    queue: list[tuple[int, tuple[str, ...]]] = sorted(
        (0, (button,)) for button in buttons
    )
    results = {0}
    paths_seen = set()
    heapq.heapify(queue)
    while True:
        try:
            current_value, button_presses = heapq.heappop(queue)
        except IndexError:
            break
        if button_presses in paths_seen:
            continue
        paths_seen.add(button_presses)
        next_button = button_presses[-1]
        next_value = handle_button(current_value, next_button)
        if next_value in results:
            # already been here
            continue
        results.add(next_value)
        next_paths = [(next_value, button_presses + (button,)) for button in buttons]
        for path in next_paths:
            heapq.heappush(queue, path)

    return sum(results)


def main():
    test_result = part_one(TEST_INPUT)
    assert test_result == 4268, test_result
    puzzle = Path("day05.txt").read_text()
    print(part_one(puzzle))
    test_result = part_two(TEST_INPUT)
    assert test_result == 35332647, test_result
    print(part_two(puzzle))


if __name__ == "__main__":
    main()

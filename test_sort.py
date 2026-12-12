# Tests for the TA Grading Queue Organizer (Quick Sort)
#
# How to run (in the VS Code terminal, inside the project folder):
#     python test_sort.py
#
# Note: sorted() is used in this file ONLY to check that my own Quick Sort
# gave the right answer. The app itself never uses sorted(), .sort() or "in".

import random
import gradio as gr
import app


# ----------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------

def expected_labels(items):
    """The correct order, worked out with sorted() (only used for checking)."""
    correct = sorted(items, key=lambda item: (item["minutes"], item["number"]))
    return [app.name_of(item) for item in correct]


def final_labels(items, strategy="First"):
    """Runs my Quick Sort and returns the final queue as a list of labels."""
    steps, before_text, after_text = app.make_steps(items, strategy)
    return steps[-1]["names"]


def read(lines):
    """Turns a list of lines into submissions, using the app's own input check."""
    return app.read_input("\n".join(lines))


def error_message(text):
    """Runs the input check and returns the error message it shows (or None)."""
    try:
        app.read_input(text)
    except gr.Error as problem:
        return getattr(problem, "message", str(problem))
    return None


def random_queue(size, rng):
    """A random valid queue (times and student numbers may repeat on purpose)."""
    lines = []
    for _ in range(size):
        number = rng.randint(1, 60)
        hour = rng.randint(8, 12)
        minute = rng.choice([0, 15, 30, 45])
        lines.append("S" + str(number) + ", " + f"{hour:02d}:{minute:02d}" + ", f.py")
    return read(lines)


def queue_in_order(size, newest_first=False, shuffled=False):
    """A queue with times 0, 1, 2, ... in order, reversed, or shuffled (seed 1)."""
    minutes = list(range(size))
    if newest_first:
        minutes.reverse()
    if shuffled:
        random.seed(1)
        random.shuffle(minutes)
    items = []
    for i in range(size):
        items.append({"id": "S" + str(i + 1), "number": i + 1, "minutes": minutes[i],
                      "time": "t" + str(minutes[i]), "file": "f.py"})
    return items


# ----------------------------------------------------------------------
# The tests. Each one returns a short description of what actually happened,
# or raises AssertionError if the result was wrong.
# ----------------------------------------------------------------------

def test_normal_queue():
    items = app.read_input(app.START_TEXT)
    result = final_labels(items)
    assert result == expected_labels(items)
    return "Sorted " + str(len(items)) + " submissions, " + result[0] + " first and " + result[-1] + " last"


def test_tie_in_time():
    items = read(["S1100, 09:14, a.py", "S1042, 09:14, b.py"])
    result = final_labels(items)
    assert result == ["S1042 (09:14)", "S1100 (09:14)"]
    return "Order: " + ", ".join(result)


def test_numeric_tie_rule():
    items = read(["S1042, 09:00, a.py", "S99, 09:00, b.py"])
    result = final_labels(items)
    assert result == ["S99 (09:00)", "S1042 (09:00)"]
    return "Order: " + ", ".join(result)


def test_all_same_time():
    items = read(["S5, 09:00, a.py", "S3, 09:00, a.py", "S6, 09:00, a.py",
                  "S1, 09:00, a.py", "S4, 09:00, a.py", "S2, 09:00, a.py"])
    result = final_labels(items)
    assert result == ["S1 (09:00)", "S2 (09:00)", "S3 (09:00)", "S4 (09:00)", "S5 (09:00)", "S6 (09:00)"]
    return "Order: S1, S2, S3, S4, S5, S6"


def test_one_submission():
    items = read(["S1, 09:00, a.py"])
    steps, before_text, after_text = app.make_steps(items, "First")
    assert steps[-1]["names"] == ["S1 (09:00)"]
    assert steps[-1]["done"] == [True]
    return "One card, marked final"


def test_already_sorted():
    items = queue_in_order(10)
    steps, before_text, after_text = app.make_steps(items, "First")
    assert steps[-1]["names"] == steps[0]["names"]
    assert all(steps[-1]["done"])
    return "Same order as before, all 10 marked final"


def test_reverse_sorted():
    # 10 submissions, latest first: S10 at 18:00 down to S1 at 09:00
    lines = []
    for number in range(10, 0, -1):
        lines.append("S" + str(number) + ", " + f"{number + 8:02d}:00" + ", f.py")
    items = read(lines)
    result = final_labels(items)
    assert result == expected_labels(items)
    return "Earliest (" + result[0] + ") first, latest (" + result[-1] + ") last"


def test_empty_queue():
    message = error_message("")
    assert message is not None and "empty" in message
    return "Message: " + message


def test_blank_lines_ignored():
    items = app.read_input("S1, 09:00, a.py\n\n   \nS2, 08:00, b.py\n")
    assert len(items) == 2
    return "2 submissions read, blank lines ignored"


def test_bad_time():
    message = error_message("S1, 25:00, a.py")
    assert message is not None and "Line 1" in message and "25:00" in message
    return "Message: " + message


def test_bad_student_id():
    message = error_message("X12, 09:00, a.py")
    assert message is not None and "Line 1" in message and "X12" in message
    return "Message: " + message


def test_wrong_number_of_parts():
    message = error_message("S1 09:00 a.py")
    assert message is not None and "Line 1" in message
    return "Message: " + message


def test_too_many():
    thirty_one = "\n".join("S" + str(i) + ", 09:00, f.py" for i in range(1, 32))
    thirty = "\n".join("S" + str(i) + ", 09:00, f.py" for i in range(1, 31))
    message = error_message(thirty_one)
    assert message is not None and "30" in message
    assert error_message(thirty) is None
    return "31 rejected with: " + message + " | 30 accepted"


def test_add_submission():
    text = app.START_TEXT
    for _ in range(5):
        text = app.add_submission(text)
        items = app.read_input(text)               # every new line must be valid
        assert final_labels(items) == expected_labels(items)
    return "5 clicks: queue grew from 7 to " + str(len(items)) + " and was sorted correctly each time"


def test_pivot_strategies_agree():
    rng = random.Random(7)
    items = random_queue(20, rng)
    results = []
    for strategy in app.STRATEGIES:
        results.append(final_labels(items, strategy))
    for result in results:
        assert result == expected_labels(items)
        assert result == results[0]
    return "All " + str(len(app.STRATEGIES)) + " strategies gave the same sorted order"


def test_random_stress():
    rng = random.Random(121)
    runs = 0
    for strategy in app.STRATEGIES:
        for _ in range(300):
            items = random_queue(rng.randint(1, 30), rng)
            steps, before_text, after_text = app.make_steps(items, strategy)
            assert steps[-1]["names"] == expected_labels(items)
            assert len(steps[-1]["names"]) == len(items)      # nothing lost or duplicated
            assert all(steps[-1]["done"])
            runs = runs + 1
    return str(runs) + " random queues (1-30 submissions, all strategies) matched sorted()"


def test_original_not_changed():
    items = read(["S3, 10:00, a.py", "S1, 08:00, b.py", "S2, 09:00, c.py"])
    before = list(items)
    app.make_steps(items, "First")
    assert items == before
    return "Input list unchanged after sorting"


def test_steps_start_and_end():
    items = read(["S3, 10:00, a.py", "S1, 08:00, b.py", "S2, 09:00, c.py"])
    steps, before_text, after_text = app.make_steps(items, "First")
    assert steps[0]["names"] == ["S3 (10:00)", "S1 (08:00)", "S2 (09:00)"]
    assert not any(steps[0]["done"])
    assert steps[-1]["caption"].startswith("Done!")
    return str(len(steps)) + " steps: starts unsorted, ends with 'Done!'"


def test_pivot_comparison_counts():
    # These are the numbers in the README table (queue of 20 submissions)
    expected = {
        "sorted":  {"First": 190, "Last": 190, "Middle": 54, "Median of three": 54},
        "random":  {"First": 60,  "Last": 66,  "Middle": 57, "Median of three": 57},
        "reverse": {"First": 190, "Last": 190, "Middle": 58, "Median of three": 60},
    }
    for order in expected:
        for strategy in expected[order]:
            if order == "sorted":
                items = queue_in_order(20)
            elif order == "reverse":
                items = queue_in_order(20, newest_first=True)
            else:
                items = queue_in_order(20, shuffled=True)
            steps, before_text, after_text = app.make_steps(items, strategy)
            actual = steps[-1]["comparisons"]
            assert actual == expected[order][strategy], (order, strategy, actual)
    return "Comparison counts match the README table (sorted: First 190, Middle 54)"


def test_midnight_and_last_minute():
    items = read(["S1, 23:59, a.py", "S2, 00:00, b.py"])
    result = final_labels(items)
    assert result == ["S2 (00:00)", "S1 (23:59)"]
    return "Order: " + ", ".join(result)


def test_only_blank_lines():
    message = error_message("\n\n  \n")
    assert message is not None and "empty" in message
    return "Message: " + message


def test_minutes_out_of_range():
    message = error_message("S1, 12:75, a.py")
    assert message is not None and "Line 1" in message and "12:75" in message
    return "Message: " + message


def test_time_with_letters():
    message = error_message("S1, ab:cd, a.py")
    assert message is not None and "Line 1" in message and "ab:cd" in message
    return "Message: " + message


def test_student_id_with_no_number():
    message = error_message("S, 09:00, a.py")
    assert message is not None and "Line 1" in message
    return "Message: " + message


def test_letter_inside_student_number():
    message = error_message("S1x, 09:00, a.py")
    assert message is not None and "Line 1" in message and "S1x" in message
    return "Message: " + message


def test_empty_student_id():
    message = error_message(", 09:00, a.py")
    assert message is not None and "Line 1" in message and "empty" in message
    return "Message: " + message


def test_error_names_the_right_line():
    message = error_message("S1, 09:00, a.py\nS2, 99:00, b.py")
    assert message is not None and "Line 2" in message and "Line 1" not in message
    return "Message: " + message


ALL_TESTS = [
    ("Normal queue (example data)", test_normal_queue),
    ("Tie in time", test_tie_in_time),
    ("Numeric tie rule", test_numeric_tie_rule),
    ("All same time", test_all_same_time),
    ("One submission", test_one_submission),
    ("Already sorted", test_already_sorted),
    ("Reverse sorted", test_reverse_sorted),
    ("Midnight and 23:59", test_midnight_and_last_minute),
    ("Empty queue", test_empty_queue),
    ("Only blank lines", test_only_blank_lines),
    ("Blank lines ignored", test_blank_lines_ignored),
    ("Bad time", test_bad_time),
    ("Minutes out of range", test_minutes_out_of_range),
    ("Time with letters", test_time_with_letters),
    ("Bad student id", test_bad_student_id),
    ("Student id with no number", test_student_id_with_no_number),
    ("Letter inside the student number", test_letter_inside_student_number),
    ("Empty student id", test_empty_student_id),
    ("Wrong number of parts", test_wrong_number_of_parts),
    ("Error names the right line", test_error_names_the_right_line),
    ("Too many submissions", test_too_many),
    ("Add submission", test_add_submission),
    ("Pivot strategies agree", test_pivot_strategies_agree),
    ("Random stress test", test_random_stress),
    ("Original input not changed", test_original_not_changed),
    ("First and last step", test_steps_start_and_end),
    ("Pivot comparison counts", test_pivot_comparison_counts),
]


if __name__ == "__main__":
    passed = 0
    for name, test in ALL_TESTS:
        try:
            actual = test()
            print("PASS  " + name + "  ->  " + actual)
            passed = passed + 1
        except AssertionError as problem:
            print("FAIL  " + name + "  ->  " + str(problem))
        except Exception as problem:
            print("ERROR " + name + "  ->  " + type(problem).__name__ + ": " + str(problem))
    print()
    print(str(passed) + " of " + str(len(ALL_TESTS)) + " tests passed")

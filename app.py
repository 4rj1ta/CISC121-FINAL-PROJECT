# TA Grading Queue Organizer
# This app shows how Quick Sort puts a queue of submissions in order
# (earliest submission first), one step at a time.

import inspect
import os
import random
import time
from html import escape
import gradio as gr


# PART 1: SETTINGS

# The pivot strategies the user can choose from
STRATEGIES = ["First", "Last", "Middle", "Random", "Median of three"]

# The colours. The names on the left are used as labels everywhere.
COLORS = {
    "Pivot": "#d25a88",
    "Being compared": "#f3ebde",
    "Final position": "#42979a",
    "Current range": "#e9f2f0",
    "Everything else": "#ffffff",
}

# Border colour and text colour of the card for each label.
# (The card background comes from COLORS above.)
CARD_LOOK = {
    "Pivot": ("#d25a88", "#ffffff"),
    "Being compared": ("#d25a88", "#d25a88"),
    "Final position": ("#42979a", "#ffffff"),
    "Current range": ("#9BBCB7", "#d25a88"),
    "Everything else": ("#ffffff", "#d25a88"),
}

# Example submissions that are already in the input box when the app opens
START_TEXT = """S1042, 09:14, a2_final.py
S2210, 08:55, a2.py
S3307, 10:20, assignment2.zip
S1188, 09:40, a2_v2.py
S4521, 08:30, lab3.py
S2999, 11:05, a2_late.py
S1100, 09:14, a2_v3.py"""

MAX_ITEMS = 30   # more than this gets too crowded on the screen


# PART 2: READING THE USER'S INPUT

def time_to_minutes(time_text):
    """Turns '09:14' into minutes after midnight (554). Returns None if it is not a real time."""
    pieces = time_text.split(":")
    if len(pieces) != 2:
        return None
    if not pieces[0].isdigit() or not pieces[1].isdigit():
        return None
    hours = int(pieces[0])
    mins = int(pieces[1])
    if hours > 23 or mins > 59:
        return None
    return hours * 60 + mins


def read_input(text):
    """Turns the text box into a list of submissions.
    Each submission is a dictionary with an id, a time and a file name.
    If something is wrong, it shows an error message to the user."""
    if text is None:
        text = ""
    items = []
    errors = []
    line_number = 0

    for line in text.split("\n"):
        line_number = line_number + 1
        if line.strip() == "":
            continue                      # skip empty lines

        parts = line.split(",")
        if len(parts) != 3:
            errors.append("Line " + str(line_number) + ": please write  student_id, HH:MM, file_name")
            continue

        student_id = parts[0].strip()
        time_text = parts[1].strip()
        file_name = parts[2].strip()
        minutes = time_to_minutes(time_text)

        if student_id == "" or file_name == "":
            errors.append("Line " + str(line_number) + ": the student id and file name cannot be empty")
        elif not student_id.startswith("S") or not student_id[1:].isdigit():
            errors.append("Line " + str(line_number) + ": '" + student_id + "' is not a valid student id (use S followed by numbers, like S1042)")
        elif minutes is None:
            errors.append("Line " + str(line_number) + ": '" + time_text + "' is not a real time (use HH:MM, like 09:30)")
        else:
            items.append({"id": student_id, "number": int(student_id[1:]), "minutes": minutes,
                          "time": time_text, "file": file_name})

    if len(errors) > 0:
        raise gr.Error("\n".join(errors))
    if len(items) == 0:
        raise gr.Error("The queue is empty. Click 'Add submission' or type some lines.")
    if len(items) > MAX_ITEMS:
        raise gr.Error("Please use " + str(MAX_ITEMS) + " submissions or fewer.")
    return items


# PART 3: QUICK SORT (no sorted() or .sort())

def is_earlier(a, b):
    """True if submission a was handed in before submission b.
    If the times are the same, the student number decides (S99 comes before S1042,
    because 99 is smaller than 1042), so there is always one clear order."""
    if a["minutes"] != b["minutes"]:
        return a["minutes"] < b["minutes"]
    return a["number"] < b["number"]


def name_of(item):
    """The short text shown for a submission, like 'S1042 (09:14)'."""
    return item["id"] + " (" + item["time"] + ")"


def swap(items, i, j, stats):
    """Swaps two submissions and counts it (only if they are different spots)."""
    if i != j:
        temp = items[i]
        items[i] = items[j]
        items[j] = temp
        stats["swaps"] = stats["swaps"] + 1


def choose_pivot(items, low, high, strategy):
    """Returns the position (index) of the pivot for the part from low to high."""
    middle = (low + high) // 2

    if strategy == "First":
        return low
    if strategy == "Middle":
        return middle
    if strategy == "Random":
        return random.randint(low, high)
    if strategy == "Median of three":
        # look at the first, middle and last submission and pick the one in the middle time-wise
        a = items[low]
        b = items[middle]
        c = items[high]
        if is_earlier(a, b):
            if is_earlier(b, c):
                return middle       # a < b < c
            elif is_earlier(a, c):
                return high         # a < c < b
            else:
                return low          # c < a < b
        else:
            if is_earlier(a, c):
                return low          # b < a < c
            elif is_earlier(b, c):
                return high         # b < c < a
            else:
                return middle       # c < b < a
    return high                     # "Last" is the default


def save_step(items, steps, done, stats, low, high, pivot, compare, depth, caption):
    """Takes a 'photo' of the queue right now so the screen can replay it later."""
    names = []
    cards = []
    for item in items:
        names.append(name_of(item))
        cards.append({"id": item["id"], "time": item["time"], "file": item["file"]})
    step = {
        "names": names,              # the queue in its current order
        "cards": cards,              # the same queue, with id, time and file for each card
        "low": low,                  # start of the part we are working on
        "high": high,                # end of the part we are working on
        "pivot": pivot,              # position of the pivot (or None)
        "compare": compare,          # position being compared (or None)
        "done": list(done),          # True for every spot that is finished
        "depth": depth,
        "comparisons": stats["comparisons"],
        "swaps": stats["swaps"],
        "caption": caption,
    }
    steps.append(step)


def quick_sort(items, low, high, depth, strategy, steps, done, stats):
    """Sorts items[low..high] by submission time. Saves a step after every action."""

    # Base case 1: nothing to sort
    if low > high:
        return

    # Base case 2: one item left, so it is already in the right place
    if low == high:
        done[low] = True
        save_step(items, steps, done, stats, low, high, None, None, depth,
                  name_of(items[low]) + " is the only one left in this part, so it is already in its final spot.")
        return

    # Step 1: choose the pivot and move it to the end of this part
    pivot_spot = choose_pivot(items, low, high, strategy)
    swap(items, pivot_spot, high, stats)
    pivot_item = items[high]
    save_step(items, steps, done, stats, low, high, high, None, depth,
              "Working on spots " + str(low + 1) + " to " + str(high + 1) + ". The pivot is "
              + name_of(pivot_item) + " (" + strategy + " strategy). It is moved to the end of this part.")

    # Step 2: go through the part. Earlier submissions are moved to the left side.
    boundary = low        # everything before 'boundary' is earlier than the pivot
    for j in range(low, high):
        current = items[j]
        stats["comparisons"] = stats["comparisons"] + 1
        if is_earlier(current, pivot_item):
            swap(items, j, boundary, stats)
            save_step(items, steps, done, stats, low, high, high, boundary, depth,
                      name_of(current) + " was handed in before the pivot, so it goes to the left side.")
            boundary = boundary + 1
        else:
            save_step(items, steps, done, stats, low, high, high, j, depth,
                      name_of(current) + " was handed in after the pivot, so it stays on the right side.")

    # Step 3: put the pivot between the two sides. It is now in its final spot.
    swap(items, boundary, high, stats)
    done[boundary] = True
    save_step(items, steps, done, stats, low, high, boundary, None, depth,
              "Everything to the left of the pivot is earlier and everything to the right is later, so "
              + name_of(pivot_item) + " is in its final spot (number " + str(boundary + 1) + ").")

    # Step 4: do the same thing again for the left part and the right part
    quick_sort(items, low, boundary - 1, depth + 1, strategy, steps, done, stats)
    quick_sort(items, boundary + 1, high, depth + 1, strategy, steps, done, stats)


def make_steps(items, strategy):
    """Runs quick sort on a copy of the queue and returns all the saved steps,
    plus the 'before' and 'after' text for the tab."""
    working = list(items)                 # copy, so the original order is kept
    count = len(working)
    steps = []
    done = [False] * count
    stats = {"comparisons": 0, "swaps": 0}

    # First step: the queue before sorting
    save_step(working, steps, done, stats, None, None, None, None, 0,
              "This is the unsorted queue. Press Next or Play to start.")

    quick_sort(working, 0, count - 1, 1, strategy, steps, done, stats)

    # Last step: everything is finished
    all_done = [True] * count
    first = working[0]
    save_step(working, steps, all_done, stats, None, None, None, None, 0,
              "Done! The queue is now in order from earliest to latest, so the TA should grade "
              + name_of(first) + ", file " + first["file"] + ", next. "
              + str(count) + " submission(s) sorted using " + str(stats["comparisons"])
              + " comparisons and " + str(stats["swaps"]) + " swaps.")

    before_text = ""
    number = 1
    for item in items:
        before_text = before_text + str(number) + ". " + item["id"] + " | " + item["time"] + " | " + item["file"] + "\n"
        number = number + 1

    after_text = ""
    number = 1
    for item in working:
        after_text = after_text + str(number) + ". " + item["id"] + " | " + item["time"] + " | " + item["file"] + "\n"
        number = number + 1

    return steps, before_text, after_text


# PART 4: SHOWING A STEP ON THE SCREEN

def show_step(steps, index):
    """Gets the saved step number 'index' ready to display.
    Each submission is drawn as a card: a small box with its spot number, id, time,
    file name and a badge. This is the only place that uses HTML.
    Returns: cards_html, caption, comparisons, swaps, depth."""
    step = steps[index]
    cards_html = '<div style="display:flex;flex-wrap:wrap;gap:12px;">'
    position = 0
    for card in step["cards"]:
        # Decide the colour label and badge for this spot (the first match wins)
        if step["done"][position]:
            label = "Final position"
            badge = "\u2714 FINAL"
        elif position == step["pivot"]:
            label = "Pivot"
            badge = "\U0001F36D PIVOT"
        elif position == step["compare"]:
            label = "Being compared"
            badge = "\U0001FAE7 COMPARING"
        elif step["low"] is not None and position >= step["low"] and position <= step["high"]:
            label = "Current range"
            badge = "In range"
        else:
            label = "Everything else"
            badge = "Queued"

        background = COLORS[label]
        border = CARD_LOOK[label][0]
        text_color = CARD_LOOK[label][1]

        # Build one card. escape() makes sure odd characters in the text cannot break the page.
        # 'ink' puts the text colour on every line of the card, so nothing can override it
        ink = "color:" + text_color + " !important;"
        cards_html = cards_html + (
            '<div style="' + ink + 'min-width:150px;padding:12px 14px;border-radius:14px;'
            'border:3px solid ' + border + ';background:' + background + ';">'
            '<div style="' + ink + 'display:flex;justify-content:space-between;gap:10px;font-size:0.8rem;font-weight:700;">'
            '<span style="' + ink + '">#' + str(position + 1) + '</span><span style="' + ink + '">' + badge + '</span></div>'
            '<div style="' + ink + 'font-size:1.1rem;font-weight:700;margin-top:6px;">' + escape(card["id"]) + '</div>'
            '<div style="' + ink + 'margin-top:4px;">\U0001F552 ' + escape(card["time"]) + '</div>'
            '<div style="' + ink + 'margin-top:2px;font-size:0.85rem;">\U0001F4C4 ' + escape(card["file"]) + '</div>'
            '</div>')
        position = position + 1
    cards_html = cards_html + "</div>"

    caption = "Step " + str(index + 1) + " of " + str(len(steps)) + ": " + step["caption"]
    return cards_html, caption, step["comparisons"], step["swaps"], step["depth"]


# PART 5: WHAT EACH BUTTON DOES

def add_submission(text):
    """Adds one random submission to the end of the input box."""
    hour = random.randint(8, 19)
    minute = random.randint(0, 59)
    new_id = "S" + str(random.randint(1000, 9999))
    file_name = random.choice(["a2.py", "a2_final.py", "assignment2.zip", "lab3.py", "report.pdf"])
    new_line = new_id + ", " + f"{hour:02d}:{minute:02d}" + ", " + file_name
    if text is None or text.strip() == "":
        return new_line
    return text.rstrip() + "\n" + new_line


def load_queue(text, strategy):
    """Reads the input, runs quick sort, saves all the steps and shows step 1."""
    items = read_input(text)
    steps, before_text, after_text = make_steps(items, strategy)
    cards_html, caption, comps, swaps, depth = show_step(steps, 0)
    return steps, 0, cards_html, caption, comps, swaps, depth, before_text, after_text


def next_click(steps, index):
    if len(steps) == 0:
        raise gr.Error("Click 'Load queue' first.")
    if index < len(steps) - 1:
        index = index + 1
    cards_html, caption, comps, swaps, depth = show_step(steps, index)
    return index, cards_html, caption, comps, swaps, depth


def back_click(steps, index):
    if len(steps) == 0:
        raise gr.Error("Click 'Load queue' first.")
    if index > 0:
        index = index - 1
    cards_html, caption, comps, swaps, depth = show_step(steps, index)
    return index, cards_html, caption, comps, swaps, depth


def play_click(steps, index, seconds):
    """Goes through the steps automatically, one every few seconds."""
    if len(steps) == 0:
        raise gr.Error("Click 'Load queue' first.")
    if index >= len(steps) - 1:
        index = 0                          # already finished, so start again
    while True:
        cards_html, caption, comps, swaps, depth = show_step(steps, index)
        yield index, cards_html, caption, comps, swaps, depth
        if index >= len(steps) - 1:
            break
        time.sleep(seconds)
        index = index + 1


# PART 6: THE PAGE (what the user sees)

# This sets the page colours (page background, text, buttons)
my_theme = gr.themes.Base().set(
    body_background_fill="#9BBCB7",
    body_background_fill_dark="#9BBCB7",
    block_background_fill="#9BBCB7",
    block_background_fill_dark="#9BBCB7",
    body_text_color="#d25a88",
    body_text_color_dark="#d25a88",
    block_title_text_color="#d25a88",
    block_title_text_color_dark="#d25a88",
    block_label_text_color="#d25a88",
    block_label_text_color_dark="#d25a88",
    input_background_fill="#ffffff",
    input_background_fill_dark="#ffffff",
    button_primary_background_fill="#d25a88",
    button_primary_background_fill_dark="#d25a88",
    button_primary_text_color="#9BBCB7",
    button_primary_text_color_dark="#9BBCB7",
    button_secondary_background_fill="#d25a88",
    button_secondary_background_fill_dark="#d25a88",
    button_secondary_text_color="#9BBCB7",
    button_secondary_text_color_dark="#9BBCB7",
    slider_color="#d25a88",
    slider_color_dark="#d25a88",
)

# Newer versions of Gradio want the theme in demo.launch(), older ones want it here.
# This checks which one you have, so the colours work either way.
launch_takes_theme = inspect.signature(gr.Blocks.launch).parameters.get("theme") is not None
page_options = {"title": "TA Grading Queue - Quick Sort"}
if not launch_takes_theme:
    page_options["theme"] = my_theme

with gr.Blocks(**page_options) as demo:

    # These two remember things between button clicks
    steps_saved = gr.State([])     # all the saved steps
    index_saved = gr.State(0)      # which step we are showing right now

    gr.Markdown("# TA Grading Queue Organizer - Quick Sort")

    with gr.Row():

        # ---------------- LEFT SIDE: legend + instructions ----------------
        with gr.Column(scale=1):
            legend_text = {
                "Pivot": "\U0001F36D Pivot",
                "Being compared": "\U0001FAE7 Being compared",
                "Final position": "\u2714 Final position",
                "Current range": "Current range",
                "Everything else": "Everything else",
            }
            legend_items = []
            for label in COLORS:
                legend_items.append((" " + legend_text[label] + " ", label))
            gr.HighlightedText(value=legend_items, color_map=COLORS, label="Colour legend",
                               combine_adjacent=False, show_inline_category=False)

            with gr.Accordion("Instructions", open=True):
                gr.Markdown(
                    "1. Type submissions in the box, one per line, like this:  \n"
                    "`student_id, HH:MM, file_name`  \n"
                    "2. Click **Add submission** to add a random one. The queue is sorted again right away.  \n"
                    "3. The pivot is the first submission by default. You can try other strategies on the right.  \n"
                    "4. Click **Load queue**.  \n"
                    "5. Click **Next** and **Back** to go step by step, or **Play** to watch it run. "
                    "**Pause** stops it.  \n"
                    "6. Read the sentence under the queue to see what just happened.  \n"
                    "7. If you change the input, click **Load queue** again."
                )

        # ---------------- MIDDLE: queue, input, controls, tab ----------------
        with gr.Column(scale=3):
            gr.Markdown("### Grading queue (earliest first)")
            queue_view = gr.HTML("<p>Click <b>Load queue</b> to see the submissions as cards.</p>")
            caption_box = gr.Textbox(label="What is happening", lines=2, interactive=False)

            with gr.Row():
                add_button = gr.Button("Add submission")
                load_button = gr.Button("Load queue", variant="primary")

            input_box = gr.Textbox(value=START_TEXT, lines=6, label="Submissions (you can edit this)")

            with gr.Row():
                back_button = gr.Button("Back")
                play_button = gr.Button("Play")
                pause_button = gr.Button("Pause")
                next_button = gr.Button("Next")
            speed_slider = gr.Slider(0.1, 2.0, value=0.6, step=0.1,
                                     label="Seconds per step (lower = faster)")

            with gr.Tabs():
                with gr.Tab("Before and after"):
                    with gr.Row():
                        before_box = gr.Textbox(label="Before (as entered)", lines=8, interactive=False)
                        after_box = gr.Textbox(label="After (sorted)", lines=8, interactive=False)

        # ---------------- RIGHT SIDE: strategy, counters, explanation ----------------
        with gr.Column(scale=1):
            strategy_box = gr.Dropdown(choices=STRATEGIES, value="First", label="Pivot strategy")
            comparisons_box = gr.Number(label="Comparisons", value=0, interactive=False)
            swaps_box = gr.Number(label="Swaps", value=0, interactive=False)
            depth_box = gr.Number(label="Recursion depth", value=0, interactive=False)

            with gr.Accordion("What is Quick Sort?", open=False):
                gr.Markdown(
                    "Quick Sort picks one item called the **pivot**. Every item that should come before it "
                    "goes to its left, and every item that should go after it goes to its right. "
                    "So the pivot is in its final sorted position. Then the same thing is done again for the "
                    "left part and the right part, until every part has 0 or 1 items. "
                    "A pivot near the middle of the array is fast. A pivot that is always the earliest "
                    "or latest item is slow."
                )

    # CONNECTING THE BUTTONS TO THE FUNCTIONS
    # The first list is what goes IN to the function, the second is where the result goes OUT.

    load_outputs = [steps_saved, index_saved, queue_view, caption_box,
                    comparisons_box, swaps_box, depth_box, before_box, after_box]

    # Add submission: first add a random line, THEN sort the whole queue again
    add_button.click(add_submission, [input_box], [input_box]).then(
        load_queue, [input_box, strategy_box], load_outputs)

    load_button.click(load_queue, [input_box, strategy_box], load_outputs)

    screen_outputs = [index_saved, queue_view, caption_box, comparisons_box, swaps_box, depth_box]

    play_event = play_button.click(play_click, [steps_saved, index_saved, speed_slider], screen_outputs)
    pause_button.click(None, None, None, cancels=[play_event])    # Pause stops Play
    next_button.click(next_click, [steps_saved, index_saved], screen_outputs, cancels=[play_event])
    back_button.click(back_click, [steps_saved, index_saved], screen_outputs, cancels=[play_event])


# This starts the app when you run:  python app.py
if __name__ == "__main__":
    launch_options = {}

    # On Render, a variable called PORT is set. The app must listen on that port,
    # and on "0.0.0.0" so people on the internet can reach it.
    # On your own computer PORT is not set, so Gradio just picks a free port by itself.
    render_port = os.environ.get("PORT")
    if render_port is not None:
        launch_options["server_name"] = "0.0.0.0"
        launch_options["server_port"] = int(render_port)

    if launch_takes_theme:
        launch_options["theme"] = my_theme

    demo.launch(**launch_options)

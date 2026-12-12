# TA Grading Queue Organizer (Quick Sort)

**Live app (Render):** [https://cisc121-final-project-cjhk.onrender.com/](https://cisc121-final-project-cjhk.onrender.com/)

## Chosen Problem

**Problem 1: TA Grading Queue Organizer.** A TA has a growing list of student submissions (`student_id`, submission time, `file_name`), and this app keeps that queue ordered by submission time, so the TA always knows whose work to grade next. The user can add new submissions with the **Add submission** button, and the app shows, step by step, how each submission moves into its place.

**Data and input:**
- The data is typed into a text box, one submission per line as `student_id, HH:MM, file_name`, for example `S1042, 09:14, a2_final.py`. Time is 24-hour, and all submissions are assumed to be from the same day.
- The app starts with 7 example submissions. The user can add, remove or change any line, or click **Add submission** to generate a random one, so the app is not tied to one example.
- The queue can hold 1 to 30 submissions, which keeps the animation readable.
- The data is **generated or typed in by the user**, so there is no `data/` folder.
- **Tie rule:** if two submissions have the same time, the smaller student number comes first. The number after the "S" is compared as a number, so `S99` comes before `S1042`.

## Chosen Algorithm

**Quick Sort** (Lomuto partition), written by hand in `quick_sort()` in `app.py`. The default pivot is the **first submission** of the part being sorted. It is swapped to the end of that part, every other submission is compared with it, and earlier ones are moved to its left. The pivot is then in its final spot, and the same steps repeat on the left part and the right part until every part has 0 or 1 submissions.

### Why this algorithm fits the problem and the data
- A grading queue is a list of records with one clear sort key (submission time), which is exactly what Quick Sort handles well. It sorts in place and averages O(n log n), which is plenty for up to 30 submissions.
- Its steps (choose a pivot, compare, move, repeat on both sides) are easy to highlight and explain, which makes it a good algorithm to teach with an animation.
- Quick Sort is **not stable**, so two submissions with the same time could end up in either order. The tie rule above gives every pair of submissions one correct order, so the result is always the same.

**Assumptions it relies on:**
- Every record has a valid time and a valid student id, so any two records can be compared.
- All submissions are from the same day, because the time is only `HH:MM`.
- Student ids are `S` followed by digits.
- A first-item pivot is simple, but **slow when the queue is already in order**, which is what happens when one submission is added to an ordered queue. Comparisons made on 20 submissions:

| Queue order | First pivot | Last pivot | Middle pivot | Median of three |
|---|---|---|---|---|
| Already sorted | 190 | 190 | 54 | 54 |
| Random order | 60 | 66 | 57 | 57 |
| Reverse order | 190 | 190 | 58 | 60 |

The pivot dropdown and the **Comparisons** counter let the user see this difference live.

### Preconditions and how the app checks them
Quick Sort does **not** need the data to be in order beforehand. It only needs every record to be comparable. The app checks this before sorting and shows a helpful error message instead of crashing:

| Check | If it fails |
|---|---|
| Each line has exactly three parts: `student_id, HH:MM, file_name` | Error naming the line |
| Student id is `S` followed by digits (e.g. `S1042`) | Error naming the line |
| Time is a real 24-hour time (`00:00` to `23:59`) | Error naming the line |
| Student id and file name are not empty | Error naming the line |
| The queue is not empty | "The queue is empty" message |
| 30 submissions or fewer | "Please use 30 submissions or fewer" message |

Blank lines are ignored. All problems are reported together, so several can be fixed at once. Clicking Next, Back or Play before loading a queue shows a "Click 'Load queue' first" message.

### What the user sees during the simulation
Each submission is a card showing its position (`#1`, `#2`, ...), student id, time and file name. The colour and badge show what is happening to it:

| Colour | Badge | Meaning |
|---|---|---|
| Dusty rose (`#d25a88`), white text | 🍭 PIVOT | The pivot: everything else in the current part is compared with it |
| Warm ivory (`#f3ebde`) | 🫧 COMPARING | The submission being compared with the pivot right now |
| Teal (`#42979a`), white text | ✔ FINAL | Already in its final position in the sorted queue |
| Slight white highlight (`#e9f2f0`) | In range | Part of the section being worked on |
| White | Queued | Not being worked on at the moment |

Also on the page:
- **A sentence for every step** in plain English, for example "S1042 (09:14) was handed in before the pivot, so it goes to the left side."
- **A final message that explains the result**, telling the TA which submission to grade next.
- **Controls:** Back, Play, Pause, Next and a speed slider, plus **Load queue** and **Add submission**.
- **Live counters:** comparisons, swaps and recursion depth.
- **A pivot strategy dropdown** (First by default), a "What is Quick Sort?" box, an instructions menu and a colour legend.
- **A Before and after tab** showing the queue as entered and the sorted queue.

The animation is a step-by-step replay: every action is saved as a snapshot, and Play, Next and Back move through the snapshots, so cards jump to their new positions rather than sliding.

### Implemented by hand
The sorting uses only comparisons (`is_earlier()`) and swaps (`swap()`). The app does **not** use `sorted()`, `list.sort()`, the `in` operator or any library function that sorts. They are used only in `test_sort.py`, to work out the correct answer to compare against. I chose to write Quick Sort by hand because the assignment requires it, and because the pivot, compare and swap steps are what the animation needs to show.

## Demo
https://drive.google.com/file/d/1MMDpdhxitRdDuY6Volq2VzlLhgaxJIr8/view?usp=sharing

## Problem Breakdown & Computational Thinking

**Data types:** the input is a **string** (the text box). It is converted into a **list** of **dictionaries**, one per submission: `{"id": str, "number": int, "minutes": int, "time": str, "file": str}`. For example, `S1042, 09:14, a2_final.py` becomes `{"id": "S1042", "number": 1042, "minutes": 554, "time": "09:14", "file": "a2_final.py"}`. The saved steps are also a list of dictionaries, and the counters are integers.

**Decomposition** (the smaller steps):
- Read and check the typed lines: `read_input()`
- Decide which of two submissions comes first (time, then student number): `is_earlier()`
- Choose a pivot: `choose_pivot()`
- Swap two submissions and count it: `swap()`
- Quick Sort itself, partitioning around the pivot and repeating on both sides: `quick_sort()`
- Save a snapshot after every action and collect them all: `save_step()` and `make_steps()`
- Draw one snapshot as cards, caption and counters: `show_step()`
- Generate one random submission: `add_submission()`

**Pattern recognition** (what repeats):
- Quick Sort repeats the same three moves on smaller and smaller parts of the queue: choose a pivot, compare every other submission with it once, put the pivot in its final spot.
- Example with the times `[3, 1, 2, 4, 7, 5, 6]` and the Median of three pivot: the pivot is the middle value of 3, 4 and 6, which is 4. Each of the other six items is compared with it once. After the first pass the queue is `[3, 1, 2] 4 [7, 5, 6]`, with 4 in its final spot. The same steps then repeat on each side.
- With the default First pivot, the first pass picks 3 and gives `[1, 2] 3 [4, 7, 5, 6]`.

**Abstraction** (what to show and what to hide):
- **Shown:** the cards, the pivot, the card being compared, the part being worked on, the finished cards, a sentence for every step, the counters, and the queue before and after.
- **Hidden:** how the queue is stored, the recursion bookkeeping, the code that draws the cards, and the input parsing details.

**Algorithm design** (input → processing → output):
- **Input:** the text box, the Add submission button and the pivot dropdown.
- **Processing:** `read_input()` checks and converts the text. `make_steps()` copies the queue, runs `quick_sort()` on the copy and saves a snapshot after every action. The original input is never changed.
- **Output (GUI):** the Gradio page shows one snapshot at a time. Next and Back move one step, Play moves through them on a timer, and Pause stops it. The caption, counters and Before and after tab update with each step. Invalid input shows an error message instead.

### Flowchart

```mermaid
flowchart TD
    A["User edits submissions or clicks Add submission"] --> B["Check input"]
    B -->|"Problem found"| C["Show error message"]
    B -->|"Valid"| D["Copy the queue and start Quick Sort on the whole queue"]
    D --> E{"Part has 2 or more submissions?"}
    E -->|"No"| F["Mark it final, save a step"]
    E -->|"Yes"| G["Choose pivot, move it to the end, save a step"]
    G --> H["Compare each submission with the pivot, move earlier ones left, save a step each time"]
    H --> I["Place pivot between the sides, mark it final, save a step"]
    I --> J["Quick Sort the left part"]
    J --> K["Quick Sort the right part"]
    K --> L{"All parts finished?"}
    F --> L
    L -->|"No"| E
    L -->|"Yes"| M["Show the steps as cards with captions and counters"]
    M --> N["Show before and after"]
```

## Steps to Run (local)

**Files in this repository:**

| File | What it is |
|---|---|
| `app.py` | The app: input checking, Quick Sort, and the Gradio page [1], [2] |
| `requirements.txt` | Dependencies (`gradio`) |
| `README.md` | This file |
| `test_sort.py` | Tests for the sorting and the input checks |
| `screenshots/` | Screenshots or GIF of the app and the test results |

**To run it:**
1. Install Python 3. (A virtual environment is optional but recommended [3].)
2. In a terminal, go to this project folder.
3. Install the requirements: `python -m pip install -r requirements.txt`
4. Start the app: `python app.py`
5. Open the `http://127.0.0.1:...` link that appears in the terminal.
6. Click **Load queue** (or **Add submission**), then use Next, Back or Play.

If you get an error about a port being unavailable, an older copy of the app is probably still running. Press `Ctrl+C` in its terminal, or close old terminals, and run `python app.py` again.

**requirements.txt** contains: `gradio`

## Render Link
[https://cisc121-final-project-cjhk.onrender.com/](https://cisc121-final-project-cjhk.onrender.com/)

## Testing

**What was tried (27 automated tests):** 
- Queues
- Edge cases (empty queue, one submission, already sorted, reverse sorted, all the same time, midnight and 23:59, blank lines)
- The tie rule
- All five pivot strategies
- Range of bad inputs.
- Correct answers were checked by hand and with Python's `sorted()`, which is used **only** in `test_sort.py`.

**Result: all 27 automated tests in `test_sort.py` passed.** Each test prints what actually happened, and the tests include 1,500 random queues across all five pivot strategies. Run `python test_sort.py` to repeat them.

<img width="873" height="207" alt="Screenshot 2026-12-11 203517" src="https://github.com/user-attachments/assets/b4384427-c934-4b73-9957-b541415a49ad" />

### Sorting tests (expected vs actual)

| Test | Input | Expected order | Actual order | Pass? |
|---|---|---|---|---|
| Normal queue (the app's built-in example, 7 submissions) | 7 lines, mixed times | S4521, S2210, S1042, S1100, S1188, S3307, S2999 | S4521, S2210, S1042, S1100, S1188, S3307, S2999 | Pass |
| Tie in time | `S1100, 09:14` and `S1042, 09:14` | S1042, S1100 | S1042, S1100 | Pass |
| Numeric tie rule | `S1042, 09:00` and `S99, 09:00` | S99, S1042 | S99, S1042 | Pass |
| All the same time | 6 submissions (`S5`, `S3`, `S6`, `S1`, `S4`, `S2`) all at 09:00 | S1, S2, S3, S4, S5, S6 | S1, S2, S3, S4, S5, S6 | Pass |
| One submission | `S1, 09:00` | S1 | S1 | Pass |
| Already sorted | 10 submissions already in order of time | Same order as before, all marked final | Same order as before, all 10 marked final | Pass |
| Reverse sorted | 10 submissions, latest first (`S10` at 18:00 down to `S1` at 09:00) | Earliest first (`S1`), latest last (`S10`) | Earliest (S1 at 09:00) first, latest (S10 at 18:00) last | Pass |
| Midnight and 23:59 | `S1, 23:59` and `S2, 00:00` | S2, S1 | S2, S1 | Pass |
| Blank lines in the input | `S1, 09:00`, a blank line, a line of spaces, `S2, 08:00` | 2 submissions read, blank lines ignored | 2 submissions read, blank lines ignored | Pass |
| Every pivot strategy (First, Last, Middle, Random, Median of three) | A random queue of 20 submissions | The same, correct order for all 5 strategies | All 5 strategies gave the same sorted order | Pass |
| 1,500 random queues (1 to 30 submissions, all 5 strategies) | Random times and student numbers | Same as the correct order worked out with `sorted()` | Same, every time | Pass |
| Nothing lost or repeated | Every random queue above | Same number of submissions out as in, all marked final | Same number out as in, all marked final | Pass |
| Original input is not changed by sorting | 3 submissions | The input list is unchanged | Input list unchanged after sorting | Pass |
| Add submission function | 5 clicks starting from the 7 example submissions | Every new line is valid and the queue sorts correctly each time | Queue grew from 7 to 12 and was sorted correctly each time | Pass |
| Start and end of the steps | 3 submissions | First step is unsorted, last step says "Done!" | 10 steps: starts unsorted, ends with "Done!" | Pass |
| Pivot comparison counts | Queues of 20 (sorted, random, reverse) | Counts match the table in "Chosen Algorithm" | Counts match (e.g. sorted: First 190, Middle 54) | Pass |

### Input-checking tests (expected vs actual)

| Test | Input | Expected | Actual | Pass? |
|---|---|---|---|---|
| Empty queue | (empty box) | A clear error message, no crash | "The queue is empty. Click 'Add submission' or type some lines." | Pass |
| Only blank lines | (blank lines) | A clear error message, no crash | "The queue is empty. Click 'Add submission' or type some lines." | Pass |
| Time out of range | `S1, 25:00, a.py` | A clear error message, no crash | "Line 1: '25:00' is not a real time (use HH:MM, like 09:30)" | Pass |
| Minutes out of range | `S1, 12:75, a.py` | A clear error message, no crash | "Line 1: '12:75' is not a real time (use HH:MM, like 09:30)" | Pass |
| Time with letters | `S1, ab:cd, a.py` | A clear error message, no crash | "Line 1: 'ab:cd' is not a real time (use HH:MM, like 09:30)" | Pass |
| Missing commas | `S1 09:00 a.py` | A clear error message, no crash | "Line 1: please write  student_id, HH:MM, file_name" | Pass |
| Student id without S | `X12, 09:00, a.py` | A clear error message, no crash | "Line 1: 'X12' is not a valid student id (use S followed by numbers, like S1042)" | Pass |
| Student id with no number | `S, 09:00, a.py` | A clear error message, no crash | "Line 1: 'S' is not a valid student id (use S followed by numbers, like S1042)" | Pass |
| Letter inside the student number | `S1x, 09:00, a.py` | A clear error message, no crash | "Line 1: 'S1x' is not a valid student id (use S followed by numbers, like S1042)" | Pass |
| Empty student id | `, 09:00, a.py` | A clear error message, no crash | "Line 1: the student id and file name cannot be empty" | Pass |
| Error names the right line | line 1 fine, line 2 `S2, 99:00, b.py` | A clear error message, no crash | "Line 2: '99:00' is not a real time (use HH:MM, like 09:30)" | Pass |
| Too many submissions | 31 lines (30 lines is accepted) | A clear error message, no crash | "Please use 30 submissions or fewer." (30 lines accepted) | Pass |

### Testing in the app (by hand)

[Fill in "Actual" and "Pass?" after clicking through the app.]

| Test | What to do | Expected | Actual | Pass? |
|---|---|---|---|---|
| Add submission | Click **Add submission** 5 times | A random submission is added each time and the queue is sorted again |Clicked 5 times, queue grew from 7 to 12, and cards re-sorted each time. |✔️|
| Step through | Click **Load queue**, then **Next** until the end | Pivot, comparisons and final cards are coloured as in the legend, and the last message says who to grade next |Loaded the queue for the sorting and animation to begin, went through sorting steps until the final one.|✔️|
| Back button | Click **Back** several times, including at step 1 | Moves back one step each time and stops at step 1 |Went back one step per click and stayed on step 1 at the start.|✔️|
| Play and Pause | Click **Play**, then **Pause** part-way | The animation runs, then stops |The animation started corresponding to step 1, then paused when 'pause' was clicked without reaching the end.|✔️|
| Speed slider | Run **Play** at the slowest and fastest speed | Steps change more slowly or quickly |Speed of the animation slowed as the slider approached right, and sped up when approached left.|✔️|
| Pivot strategies | Load the same queue with each strategy | Different pivots and counters, same final order |Ran all 5 strategies on the example queue. First pivot and counters differed per run (First: 11 comparisons, Median-ofthree: 10 comparisons), and every run ended in the same order. Random gave a different pivot on repeat runs.|✔️|
| Bad input in the app | Enter `S1, 25:00, a.py` and click **Load queue** | An error message naming line 1 appears and the app keeps working | See screenshot: <img width="542" height="138" alt="Screenshot 2026-12-11 211343" src="https://github.com/user-attachments/assets/0d16090b-c954-4b3f-a143-d14ff5ddb7fb" /> |✔️|
| Buttons before loading | Click **Next** before **Load queue** | "Click 'Load queue' first" message | See screenshot: <img width="550" height="146" alt="Screenshot 2026-12-11 211610" src="https://github.com/user-attachments/assets/348d47ce-b9f4-4d58-8640-b9b83108d1fb" /> |✔️|

## Author & Acknowledgment

**Author:** Arjita Chaudhary (20582410), CISC 121, Fall 2026

**AI use:** I used Claude AI as a learning tool to gain more clarity on the assignment’s requirements, to help plan the app, explain the code and format this README. I wrote the initial logic behind the algorithm, and designed a basic Gradio interface, ran the app and the tests myself; then back-and-forth with Claude, co-wrote and reviewed the code to modify the UI's aesthetics, final code formatting for app.py, and formatting this README. Everything has been reviewed by me before submission to ensure cohesion.

**Sources:** Gradio was learned from [1] and [2], and the Python virtual environment was set up following [3].

**References** (IEEE style)

- [1] Gradio, "Quickstart," *Gradio Guides*. Accessed: Dec. 11, 2026. [Online]. Available: https://gradio.app/guides/quickstart
- [2] R. Ferdousi, "Build & Share Python Apps Instantly with Gradio and Hugging Face," *Medium*, Oct. 19, 2025. Accessed: Dec. 11, 2026. [Online]. Available: https://medium.com/%40turna.fardousi/build-share-python-apps-instantly-with-gradio-and-hugging-face-cb36d100d5e9
- [3] Tech With Tim, "Python Virtual Environments - Full Tutorial for Beginners," *YouTube*, Mar. 16, 2024. Accessed: Dec. 11, 2026. [Online Video]. Available: https://www.youtube.com/watch?v=Y21OR1OPC9A

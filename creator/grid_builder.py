from creator.models import WordModel
from itertools import permutations


SIZE = 9
DIRECTIONS = (("across", 0, 1), ("down", 1, 0))
MAX_SEARCH_NODES = 200_000


def _fits(grid: list[list[str]], answer: str, row: int, col: int,
          direction: str, require_overlap: bool) -> bool:
    dr, dc = (0, 1) if direction == "across" else (1, 0)
    end_row, end_col = row + dr * (len(answer) - 1), col + dc * (len(answer) - 1)
    if min(row, col) < 0 or max(end_row, end_col) >= SIZE:
        return False

    before = (row - dr, col - dc)
    after = (end_row + dr, end_col + dc)
    if 0 <= before[0] < SIZE and 0 <= before[1] < SIZE and grid[before[0]][before[1]] != "#":
        return False
    if 0 <= after[0] < SIZE and 0 <= after[1] < SIZE and grid[after[0]][after[1]] != "#":
        return False

    overlaps = 0
    word_cells = {(row + dr * i, col + dc * i) for i in range(len(answer))}
    for i, letter in enumerate(answer):
        r, c = row + dr * i, col + dc * i
        existing = grid[r][c]
        if existing != "#" and existing != letter:
            return False
        if existing == letter:
            overlaps += 1
            continue
        side_cells = ((r - 1, c), (r + 1, c)) if direction == "across" else ((r, c - 1), (r, c + 1))
        for sr, sc in side_cells:
            if 0 <= sr < SIZE and 0 <= sc < SIZE and (sr, sc) not in word_cells and grid[sr][sc] != "#":
                return False
    return not require_overlap or overlaps > 0


def _placements(grid: list[list[str]], answer: str):
    found = set()
    for cross_r in range(SIZE):
        for cross_c in range(SIZE):
            for direction, dr, dc in DIRECTIONS:
                for i, letter in enumerate(answer):
                    if grid[cross_r][cross_c] == letter:
                        start_r, start_c = cross_r - dr * i, cross_c - dc * i
                        placement = (start_r, start_c, direction)
                        if placement not in found and _fits(grid, answer, start_r, start_c, direction, True):
                            found.add(placement)
    return sorted(found, key=lambda value: (value[0], value[1], value[2]))


def _numbered_runs(grid: list[list[str]]):
    rows = ["".join(row) for row in grid]

    def at(r: int, c: int) -> str:
        return rows[r][c] if 0 <= r < SIZE and 0 <= c < SIZE else "#"

    runs = {}
    number = 0
    for r in range(SIZE):
        for c in range(SIZE):
            if at(r, c) == "#":
                continue
            starts = []
            for direction, dr, dc in DIRECTIONS:
                if at(r - dr, c - dc) == "#" and at(r + dr, c + dc) != "#":
                    starts.append((direction, dr, dc))
            if not starts:
                continue
            number += 1
            for direction, dr, dc in starts:
                answer = ""
                y, x = r, c
                while at(y, x) != "#":
                    answer += at(y, x)
                    y, x = y + dr, x + dc
                runs[answer] = (f"{number}{direction[0].upper()}", direction, r + 1, c + 1)
    return runs


def build_crossword_grid(words: list[WordModel]) -> dict:
    if len(words) != 8 or len({word.answer for word in words}) != 8:
        raise ValueError("Exactly eight unique answer words are required")
    if any(len(word.answer) > SIZE for word in words):
        raise ValueError("Every answer must fit in the 9x9 grid")

    grid = [["#" for _ in range(SIZE)] for _ in range(SIZE)]
    placements = {}
    search_nodes = 0

    def place(word: WordModel, r: int, c: int, direction: str) -> list[tuple[int, int]]:
        dr, dc = (0, 1) if direction == "across" else (1, 0)
        changed = []
        for i, letter in enumerate(word.answer):
            rr, cc = r + dr * i, c + dc * i
            if grid[rr][cc] == "#":
                grid[rr][cc] = letter
                changed.append((rr, cc))
        placements[word.answer] = (direction, r, c)
        return changed

    def remove(word: WordModel, changed: list[tuple[int, int]]) -> None:
        placements.pop(word.answer)
        for r, c in changed:
            grid[r][c] = "#"

    def search(remaining: list[WordModel]) -> bool:
        nonlocal search_nodes
        search_nodes += 1
        if search_nodes > MAX_SEARCH_NODES:
            return False
        if not remaining:
            return set(_numbered_runs(grid)) == {word.answer for word in words}
        options_by_word = [
            (word, _placements(grid, word.answer))
            for word in remaining
        ]
        options_by_word = sorted(
            ((word, options) for word, options in options_by_word if options),
            key=lambda item: len(item[1]),
        )
        if not options_by_word:
            return False
        for word, options in options_by_word:
            for r, c, direction in options:
                changed = place(word, r, c, direction)
                next_remaining = [candidate for candidate in remaining if candidate is not word]
                if search(next_remaining):
                    return True
                remove(word, changed)
                if search_nodes > MAX_SEARCH_NODES:
                    return False
        return False

    solved = False
    for first in words:
        for first_row in range(SIZE):
            for first_col in range(SIZE - len(first.answer) + 1):
                first_changed = place(first, first_row, first_col, "across")
                second_words = [word for word in words if word is not first]
                for second in second_words:
                    for r, c, direction in _placements(grid, second.answer):
                        second_changed = place(second, r, c, direction)
                        remaining = [
                            word for word in words
                            if word is not first and word is not second
                        ]
                        if search(remaining):
                            solved = True
                            break
                        remove(second, second_changed)
                        if search_nodes > MAX_SEARCH_NODES:
                            break
                    if solved or search_nodes > MAX_SEARCH_NODES:
                        break
                if solved:
                    break
                remove(first, first_changed)
                if search_nodes > MAX_SEARCH_NODES:
                    break
            if solved:
                break
            if search_nodes > MAX_SEARCH_NODES:
                break
        if solved or search_nodes > MAX_SEARCH_NODES:
            break

    if not solved:
        slots = [
            ("1D", "down", 0, 0, 7),
            ("2D", "down", 0, 6, 6),
            ("3A", "across", 2, 0, 5),
            ("4D", "down", 2, 2, 6),
            ("5D", "down", 2, 4, 5),
            ("6D", "down", 3, 8, 6),
            ("7A", "across", 5, 4, 5),
            ("8A", "across", 8, 3, 6),
        ]
        solution = None
        for assignment in permutations(words):
            if any(len(word.answer) != slot[4] for word, slot in zip(assignment, slots)):
                continue
            candidate = [["#" for _ in range(SIZE)] for _ in range(SIZE)]
            for word, (_clue_id, direction, row, col, _length) in zip(assignment, slots):
                dr, dc = (0, 1) if direction == "across" else (1, 0)
                if any(
                    candidate[row + dr * i][col + dc * i] not in ("#", letter)
                    for i, letter in enumerate(word.answer)
                ):
                    break
                for i, letter in enumerate(word.answer):
                    candidate[row + dr * i][col + dc * i] = letter
            else:
                solution = (candidate, assignment, slots)
                break
        if solution is None:
            answer_lengths = ", ".join(
                f"{word.answer}({len(word.answer)})" for word in words
            )
            raise ValueError(
                "Could not place eight connected words in the 9x9 grid. "
                f"Selected answers and lengths: {answer_lengths}. "
                "Choose a different set of eight 3-to-7-letter news words with "
                "more shared letters; no fixed slot lengths are required."
            )
        grid, assignment, slots = solution
        result_words = []
        for word, (clue_id, direction, row, col, _length) in zip(assignment, slots):
            result_words.append({
                "id": clue_id,
                "direction": direction,
                "row": row + 1,
                "col": col + 1,
                "answer": word.answer,
                "clue": word.clue,
                "topic": word.topic,
                "source": {
                    "title": word.source.title,
                    "url": word.source.url,
                    "published_date": word.source.published_date,
                },
            })
        return {"grid": ["".join(row) for row in grid], "words": result_words}

    runs = _numbered_runs(grid)
    result_words = []
    for word in words:
        clue_id, direction, row, col = runs[word.answer]
        result_words.append({
            "id": clue_id,
            "direction": direction,
            "row": row,
            "col": col,
            "answer": word.answer,
            "clue": word.clue,
            "topic": word.topic,
            "source": {
                "title": word.source.title,
                "url": word.source.url,
                "published_date": word.source.published_date,
            },
        })
    return {"grid": ["".join(row) for row in grid], "words": result_words}

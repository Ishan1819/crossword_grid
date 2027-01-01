import re

from check_puzzle import check


def validate_grid(puzzle: dict) -> list[str]:
    try:
        return check(puzzle)
    except Exception as exc:
        return [f"invalid puzzle structure: {exc.__class__.__name__}: {exc}"]


def assert_valid(puzzle: dict) -> None:
    grid = puzzle.get("grid")
    words = puzzle.get("words", [])
    errors = []
    if not isinstance(grid, list) or len(grid) != 9 or any(len(row) != 9 for row in grid):
        errors.append("grid must be 9 rows of 9 characters")
    if len(words) != 8:
        errors.append("need exactly 8 words")
    if grid:
        cells = {(r, c) for r in range(9) for c in range(9) if grid[r][c] != "#"}
        seen = set()
        todo = list(cells)[:1]
        while todo:
            r, c = todo.pop()
            if (r, c) in seen or (r, c) not in cells:
                continue
            seen.add((r, c))
            todo += [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]
        if seen != cells:
            errors.append("words are not all connected")
    if errors:
        raise ValueError("; ".join(errors))

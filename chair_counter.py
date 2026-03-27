"""Count chair types per room in an ASCII floor plan."""

from collections import deque
from pathlib import Path
from typing import Annotated

import typer


WALL_CHARS = {"+", "-", "|", "/"}
CHAIR_TYPES = ("W", "P", "S", "C")


def parse_grid(text: str) -> list[list[str]]:
    lines = text.rstrip("\n").split("\n")
    max_width = max(len(line) for line in lines)
    return [list(line.ljust(max_width)) for line in lines]


def flood_fill(grid: list[list[str]], visited: list[list[bool]], start_r: int, start_c: int) -> set[tuple[int, int]]:
    rows, cols = len(grid), len(grid[0])
    region = set()
    queue = deque([(start_r, start_c)])
    visited[start_r][start_c] = True
    while queue:
        r, c = queue.popleft()
        region.add((r, c))
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and not visited[nr][nc] and grid[nr][nc] not in WALL_CHARS:
                visited[nr][nc] = True
                queue.append((nr, nc))
    return region


def extract_room_name(grid: list[list[str]], region: set[tuple[int, int]]) -> str | None:
    """Find a (room name) pattern within the region by scanning row by row."""
    rows_in_region = {}
    for r, c in region:
        rows_in_region.setdefault(r, []).append(c)

    for r in sorted(rows_in_region):
        cols = sorted(rows_in_region[r])
        line = "".join(grid[r][c] for c in cols)
        start = line.find("(")
        end = line.find(")")
        if start != -1 and end != -1 and end > start:
            return line[start + 1 : end]
    return None


def count_chairs(grid: list[list[str]], region: set[tuple[int, int]]) -> dict[str, int]:
    counts = {ch: 0 for ch in CHAIR_TYPES}
    for r, c in region:
        ch = grid[r][c]
        if ch in counts:
            counts[ch] += 1
    return counts


def format_counts(counts: dict[str, int]) -> str:
    return ", ".join(f"{ch}: {counts[ch]}" for ch in CHAIR_TYPES)


def main(
    floor_plan: Annotated[
        Path,
        typer.Argument(help="Path to the ASCII floor plan file.", exists=True, readable=True),
    ],
    verbose: Annotated[
        bool,
        typer.Option("--verbose", "-v", help="Enable verbose logging."),
    ] = False,
) -> None:
    """Count chair types per room in an ASCII floor plan."""
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.WARNING,
        format="%(levelname)s: %(message)s",
    )

    text = floor_plan.read_text()

    grid = parse_grid(text)
    rows, cols = len(grid), len(grid[0])
    visited = [[False] * cols for _ in range(rows)]

    # Mark wall cells as visited so they're skipped
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] in WALL_CHARS:
                visited[r][c] = True

    # Find all regions via flood fill
    rooms: dict[str, dict[str, int]] = {}
    for r in range(rows):
        for c in range(cols):
            if not visited[r][c]:
                region = flood_fill(grid, visited, r, c)
                name = extract_room_name(grid, region)
                if name is not None:
                    rooms[name] = count_chairs(grid, region)

    # Compute totals
    total = {ch: sum(rooms[room][ch] for room in rooms) for ch in CHAIR_TYPES}

    # Output (stdout — consumed by the old system)
    print("total:")
    print(format_counts(total))
    for name in sorted(rooms):
        print(f"{name}:")
        print(format_counts(rooms[name]))


if __name__ == "__main__":
    typer.run(main)

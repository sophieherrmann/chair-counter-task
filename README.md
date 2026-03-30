# Chair Counter

CLI tool that reads ASCII floor plans and counts chair types per room.

Built for Apartment And Chair Delivery Limited to automate the manual counting process for their legacy floor plan format.

## Chair types

| Code | Type          |
|------|---------------|
| W    | Wooden chair  |
| P    | Plastic chair |
| S    | Sofa chair    |
| C    | China chair   |

## Floor plan format

- Walls: `+`, `-`, `|`, `/`, `\`
- Room names: enclosed in parentheses, e.g. `(living room)`
- Chairs: single uppercase letters (`W`, `P`, `S`, `C`) placed inside rooms

Example:

```
+-----------+--------------------+
|           |                    |
| (closet)  |       S            |
|         P |                    |
|          C|                    |
+-----------+                    |
|                                |
|           (living room)        |
|  W                          W  |
+--------------------------------+
```

## Setup

Requires Python 3.14 and [uv](https://docs.astral.sh/uv/).

```sh
uv sync
```

## Usage

```sh
uv run python chair_counter.py <floor_plan_file>
```

Example:

```sh
uv run python chair_counter.py example_data/rooms.txt
```

Output:

```
total:
W: 14, P: 7, S: 3, C: 1
balcony:
W: 0, P: 2, S: 0, C: 0
bathroom:
W: 0, P: 1, S: 0, C: 0
...
```

Use `--verbose` / `-v` for debug output (printed to stderr):

```sh
uv run python chair_counter.py example_data/rooms.txt -v
```

## How it works

1. Parses the floor plan file into a 2D character grid
2. Uses BFS flood-fill to discover connected regions (rooms), treating wall characters as boundaries
3. Extracts room names from `(name)` patterns within each region
4. Counts chair characters per region
5. Outputs totals and per-room counts (rooms sorted alphabetically)

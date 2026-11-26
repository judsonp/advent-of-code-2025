from dataclasses import dataclass
from pathlib import Path

Cell = tuple[int, int]
Shape = frozenset[Cell]


@dataclass(frozen=True)
class Region:
    width: int
    height: int
    counts: tuple[int, ...]


def parse_input(data: str) -> tuple[list[Shape], list[Region]]:
    shapes: list[Shape] = []
    regions: list[Region] = []
    for block in data.strip().split("\n\n"):
        lines = block.splitlines()
        if "x" in lines[0].split(":", 1)[0]:
            for line in lines:
                size, counts = line.split(":", 1)
                width, height = (int(n) for n in size.split("x"))
                regions.append(
                    Region(width, height, tuple(int(n) for n in counts.split())),
                )
        else:
            shapes.append(
                frozenset(
                    (r, c)
                    for r, row in enumerate(lines[1:])
                    for c, ch in enumerate(row)
                    if ch == "#"
                ),
            )
    return shapes, regions


def normalize(cells: set[Cell] | Shape) -> Shape:
    min_r = min(r for r, _ in cells)
    min_c = min(c for _, c in cells)
    return frozenset((r - min_r, c - min_c) for r, c in cells)


def orientations(shape: Shape) -> set[Shape]:
    """All distinct rotations and reflections of a shape."""
    result: set[Shape] = set()
    current = set(shape)
    for _ in range(4):
        current = {(c, -r) for r, c in current}
        result.add(normalize(current))
        result.add(normalize({(r, -c) for r, c in current}))
    return result


def placement_masks(
    shapes: list[Shape], width: int, height: int,
) -> list[list[tuple[int, int]]]:
    """For each grid cell, every (shape index, bitmask) placement whose first
    cell (in row-major order) lands on that cell and stays within bounds."""
    anchored: list[tuple[int, list[Cell]]] = []
    for i, shape in enumerate(shapes):
        for orient in orientations(shape):
            ar, ac = min(orient)
            anchored.append((i, [(r - ar, c - ac) for r, c in orient]))

    result: list[list[tuple[int, int]]] = []
    for row in range(height):
        for col in range(width):
            here = []
            for i, offsets in anchored:
                cells = [(row + dr, col + dc) for dr, dc in offsets]
                if all(0 <= r < height and 0 <= c < width for r, c in cells):
                    here.append((i, sum(1 << (r * width + c) for r, c in cells)))
            result.append(here)
    return result


def backtrack(
    masks: list[list[tuple[int, int]]], counts: list[int], full: int, slack: int,
) -> bool:
    """Fill the grid cell by cell: the first empty cell must either be the
    first cell of some present, or be left empty (using one unit of slack)."""
    remaining = sum(counts)

    def solve(occupied: int, slack: int) -> bool:
        nonlocal remaining
        if remaining == 0:
            return True
        free = ~occupied & full
        pos = (free & -free).bit_length() - 1
        for i, mask in masks[pos]:
            if counts[i] and not occupied & mask:
                counts[i] -= 1
                remaining -= 1
                found = solve(occupied | mask, slack)
                counts[i] += 1
                remaining += 1
                if found:
                    return True
        return slack > 0 and solve(occupied | (1 << pos), slack - 1)

    return solve(0, slack)


def can_fit(shapes: list[Shape], region: Region) -> bool:
    width, height, counts = region.width, region.height, region.counts
    needed = sum(len(shapes[i]) * n for i, n in enumerate(counts))
    slack = width * height - needed

    # Not enough area, even with perfect packing.
    if slack < 0:
        return False

    # If every present gets its own bounding box, it trivially fits.
    box_h = max(r for s in shapes for r, _ in s) + 1
    box_w = max(c for s in shapes for _, c in s) + 1
    if (width // box_w) * (height // box_h) >= sum(counts):
        return True

    masks = placement_masks(shapes, width, height)
    full = (1 << (width * height)) - 1
    return backtrack(masks, list(counts), full, slack)


def part_one(data: tuple[list[Shape], list[Region]]) -> int:
    shapes, regions = data
    return sum(can_fit(shapes, region) for region in regions)


def test_parse_input() -> None:
    with Path("example.txt").open() as f:
        shapes, regions = parse_input(f.read())
    assert len(shapes) == 6
    assert shapes[4] == {(0, 0), (0, 1), (0, 2), (1, 0), (2, 0), (2, 1), (2, 2)}
    assert regions[1] == Region(12, 5, (1, 0, 1, 0, 2, 2))


def test_orientations() -> None:
    with Path("example.txt").open() as f:
        shapes, _ = parse_input(f.read())
    assert len(orientations(shapes[5])) == 2
    assert len(orientations(shapes[0])) == 8


def test_can_fit() -> None:
    with Path("example.txt").open() as f:
        shapes, regions = parse_input(f.read())
    assert [can_fit(shapes, r) for r in regions] == [True, True, False]


def test_part_one() -> None:
    with Path("example.txt").open() as f:
        data = parse_input(f.read())
    assert part_one(data) == 2


if __name__ == "__main__":
    with Path("input.txt").open() as f:
        data = parse_input(f.read())

    print(f"Part 1: {part_one(data)}")

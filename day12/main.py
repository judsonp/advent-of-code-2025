from pathlib import Path


def parse_input(data: str) -> list[str]:
    return data.splitlines()


def part_one(data: list[str]) -> int:
    raise NotImplementedError


def part_two(data: list[str]) -> int:
    raise NotImplementedError


def test_parse_input() -> None:
    with Path("example.txt").open() as f:
        data = parse_input(f.read())
    assert data is not None


def test_part_one() -> None:
    with Path("example.txt").open() as f:
        data = parse_input(f.read())
    assert part_one(data) == 0


if __name__ == "__main__":
    with Path("input.txt").open() as f:
        data = parse_input(f.read())

    print(f"Part 1: {part_one(data)}")
    print(f"Part 2: {part_two(data)}")

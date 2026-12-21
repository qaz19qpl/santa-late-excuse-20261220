"""Write Santa's excuse for a late Christmas delivery to /output/entry.txt."""

import os


EXCUSE = (
    "Sorry I'm late, love \u2014 a raccoon claimed squatter's rights "
    "in your chimney and demanded a present before he'd let me past."
)


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    path = "/output/entry.txt"
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(EXCUSE + "\n")
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()

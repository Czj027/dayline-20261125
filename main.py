"""Deliver the frozen edition to the offline judging container."""

from pathlib import Path
from shutil import copyfile


def main():
    image = Path(__file__).with_name("entry.png").resolve()
    output = Path("/output/entry.png")
    output.parent.mkdir(parents=True, exist_ok=True)
    copyfile(image, output)


if __name__ == "__main__":
    main()

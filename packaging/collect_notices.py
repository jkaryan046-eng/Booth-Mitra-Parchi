from importlib.metadata import distributions
from pathlib import Path
from shutil import copyfile
import sys


def collect(target):
    for distribution in distributions():
        name = distribution.metadata["Name"]
        for entry in distribution.files or ():
            parts = Path(entry).parts
            for part in parts:
                if part.endswith(".dist-info") or part.endswith(".egg-info"):
                    relative = parts[parts.index(part) + 1:]
                    break
            else:
                continue
            if not any("license" in part.lower() or part.upper() in {"COPYING", "NOTICE", "NOTICE.TXT"}
                       for part in relative):
                continue
            source = distribution.locate_file(entry)
            if source.is_file():
                destination = target.joinpath(name, *relative)
                destination.parent.mkdir(parents=True, exist_ok=True)
                copyfile(source, destination)


if __name__ == "__main__":
    collect(Path(sys.argv[1]))

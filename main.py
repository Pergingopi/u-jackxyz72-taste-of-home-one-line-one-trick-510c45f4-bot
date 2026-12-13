"""Emit one home-recipe line for the blind judge.

Gate, in short: /output/entry.txt, UTF-8, between 1 and 200 characters,
never blank.  This program is standard library only, touches no network,
and is deterministic -- run it twice, read the same rendang twice.
"""

import os
import shutil
import sys
import tempfile

# Dish first, gloss second, trick last: kerisik fried a breath past
# burnt, with the smoke alarm cast as the applause it secretly is.
HOME_LINE = (
    "Mum's beef rendang, spoon-tender, mahogany-dark and glossy with "
    "toasted coconut, tastes like home because she fries the kerisik "
    "one breath past burnt and calls the smoke alarm her applause."
)

OUTPUT_NAME = "entry.txt"
DEFAULT_OUTPUT = "/output"


def resolve_output_dir(argv, environ):
    """Pick the destination: explicit argument, environment, default."""
    if len(argv) > 1 and argv[1]:
        return argv[1]
    return environ.get("OUTPUT_DIR") or DEFAULT_OUTPUT


def empty_folder(folder):
    """Clear a folder's contents, never the folder itself.

    /output may be a mount point in the grader sandbox; removing it
    would fail, while emptying it is always safe.
    """
    for child in os.listdir(folder):
        target = os.path.join(folder, child)
        if os.path.isdir(target) and not os.path.islink(target):
            shutil.rmtree(target)
        else:
            os.unlink(target)


def encode_line(line):
    """Return the exact bytes for entry.txt: the line plus a newline."""
    return (line + "\n").encode("utf-8")


def publish(folder, line):
    """Stage the line inside the folder, then rename it into place."""
    descriptor, staging = tempfile.mkstemp(dir=folder, prefix=".staging-")
    try:
        with os.fdopen(descriptor, "wb") as sink:
            sink.write(encode_line(line))
        # A secure temp file starts life 0600; the grader reads as
        # somebody else, so widen it before the rename.
        os.chmod(staging, 0o644)
        os.replace(staging, os.path.join(folder, OUTPUT_NAME))
    except BaseException:
        if os.path.exists(staging):
            os.unlink(staging)
        raise


def main(argv=None, environ=None):
    folder = resolve_output_dir(
        sys.argv if argv is None else argv,
        os.environ if environ is None else environ,
    )
    os.makedirs(folder, exist_ok=True)
    empty_folder(folder)
    publish(folder, HOME_LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

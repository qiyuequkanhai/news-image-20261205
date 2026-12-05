#!/usr/bin/env python3
"""Entry point for news-image-20261205.

Copies the committed front-page image (entry.png, in this repository's
root) into the directory named by the MAKEFUN_OUTPUT_DIR environment
variable. Pure standard library, no network, no randomness.

The grading sandbox runs this as a read-only user, so this script writes
nothing into the repository directory or the current working directory:
its only write target is $MAKEFUN_OUTPUT_DIR/entry.png.
"""

import os
import shutil
import sys


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("error: MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1

    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    if not os.path.isfile(src):
        print("error: entry.png not found next to main.py: %s" % src,
              file=sys.stderr)
        return 1

    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("copied %s -> %s" % (src, dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())

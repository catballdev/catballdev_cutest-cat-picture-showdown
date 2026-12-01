"""Run the local draw_entry to produce entry.png for the submission.

Writes a deterministic PNG into $MAKEFUN_OUTPUT_DIR (or /output).
The drawing code uses only the Python standard library so it runs in
minimal sandboxes without external dependencies.
"""

import os
import sys
import argparse
from pathlib import Path


def get_out_dir(env_name='MAKEFUN_OUTPUT_DIR', default='/output'):
    """Return a pathlib.Path for the destination directory, creating it.

    Kept small to make main() clearer and easier to test.
    """
    out = Path(os.environ.get(env_name, default))
    out.mkdir(parents=True, exist_ok=True)
    return out


def main():
    # Resolve the package directory and make it importable so we can
    # import the local draw_entry module by name.
    proj_dir = Path(__file__).resolve().parent
    sys.path.insert(0, str(proj_dir))
    import draw_entry

    # Destination directory (use helper to create it)
    out_dir = get_out_dir()
    out_path = out_dir / 'entry.png'
    # Produce the picture (deterministic) and write the PNG file
    draw_entry.draw_picture(out_path)

    # Ensure a sensible file mode is set for consumers
    try:
        os.chmod(out_path, 0o644)
    except Exception:
        # Not fatal on filesystems that don't support chmod
        pass


if __name__ == '__main__':
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--help', action='store_true', help='show help')
    args = parser.parse_args()
    if args.help:
        print('Usage: main.py  # writes entry.png to $MAKEFUN_OUTPUT_DIR or /output')
        sys.exit(0)
    main()

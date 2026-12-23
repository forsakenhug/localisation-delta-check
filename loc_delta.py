"""Compare recognised localisation key occurrences before and after an export."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys

HEADER = re.compile(r"^[ \t]*(l_[A-Za-z0-9_]+):[ \t]*(?:#.*)?$")
ENTRY = re.compile(r'^[ \t]*([A-Za-z0-9_.-]+)[ \t]*:(?:[0-9]+)?[ \t]*"')


def read_keys(path):
    language = None
    keys = defaultdict(list)
    for line_no, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        header = HEADER.match(line)
        if language is None:
            if not header:
                raise ValueError(f"{path}: expected l_language: header at line {line_no}")
            language = header[1]
        elif header:
            raise ValueError(f"{path}: unexpected second language header at line {line_no}")
        else:
            entry = ENTRY.match(line)
            if entry:
                keys[entry[1]].append(line_no)
    if language is None:
        raise ValueError(f"{path}: no language header")
    return language, keys


def added_duplicates(before, after):
    lang, old = read_keys(before)
    after_lang, new = read_keys(after)
    if lang != after_lang:
        raise ValueError(f"language mismatch: {lang} versus {after_lang}")
    return {
        "language": lang,
        "new_duplicate_occurrences": [
            {"key": key, "before_count": len(old.get(key, ())), "after_lines": lines}
            for key, lines in sorted(new.items())
            if len(lines) > max(1, len(old.get(key, ())))
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        result = added_duplicates(args.before, args.after)
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 1 if result["new_duplicate_occurrences"] else 0


if __name__ == "__main__":
    sys.exit(main())

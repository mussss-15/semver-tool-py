#!/usr/bin/env python3
"""Parse, compare, validate, and bump semantic version strings."""

import argparse
import re
import sys

SEMVER_RE = re.compile(
    r"^v?(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)"
    r"(?:-(?P<pre>[0-9A-Za-z.-]+))?(?:\+(?P<build>[0-9A-Za-z.-]+))?$"
)


def parse_semver(raw: str):
    m = SEMVER_RE.match(raw.strip())
    if not m:
        raise ValueError(f"Invalid semver: {raw}")
    return int(m["major"]), int(m["minor"]), int(m["patch"]), m["pre"] or "", m["build"] or ""


def compare_key(parsed):
    maj, min_, pat, pre, _ = parsed
    # Release version sorts after prerelease
    return (maj, min_, pat, 1 if not pre else 0, pre)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate, compare, and bump semantic version strings."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_val = sub.add_parser("validate", help="Validate a semver string.")
    p_val.add_argument("version")
    p_bump = sub.add_parser("bump", help="Bump major, minor, or patch version.")
    p_bump.add_argument("part", choices=["major", "minor", "patch"])
    p_bump.add_argument("version")
    p_cmp = sub.add_parser("compare", help="Compare two semver strings.")
    p_cmp.add_argument("a")
    p_cmp.add_argument("b")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if args.cmd == "validate":
            parse_semver(args.version)
            print("valid")
            return 0
        if args.cmd == "bump":
            maj, min_, pat, _, _ = parse_semver(args.version)
            if args.part == "major":
                maj, min_, pat = maj + 1, 0, 0
            elif args.part == "minor":
                min_, pat = min_ + 1, 0
            else:
                pat += 1
            print(f"{maj}.{min_}.{pat}")
            return 0
        ka, kb = compare_key(parse_semver(args.a)), compare_key(parse_semver(args.b))
        print(-1 if ka < kb else (1 if ka > kb else 0))
        return 0
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Generate the independent Celestial Plasma desktop theme."""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "desktoptheme", "celestial")
TOKENS = os.path.join(ROOT, "tokens", "celestial-tokens.json")

sys.path.insert(0, os.path.join(ROOT, "art"))

import plasma
import plasmastyle
import plasmastyle_controls


def render_all():
    with open(TOKENS, encoding="utf-8") as f:
        tokens = json.load(f)

    generated = {
        "plasma": plasma.render_all(),
        "surfaces": plasmastyle.render_all(tokens),
        "controls": plasmastyle_controls.render_all(),
    }

    assets = {}
    for generator, files in generated.items():
        overlap = set(assets) & set(files)
        if overlap:
            raise RuntimeError(
                f"{generator} generated duplicate paths: {sorted(overlap)}"
            )
        assets.update(files)

    return assets


def stale():
    outdated = []

    for relative_path, content in render_all().items():
        full_path = os.path.join(OUT, relative_path)

        try:
            with open(full_path, encoding="utf-8") as f:
                if f.read() == content:
                    continue
        except OSError:
            pass

        outdated.append(relative_path)

    return sorted(outdated)


def main(argv):
    if "--check" in argv[1:]:
        outdated = stale()

        for path in outdated:
            print(f"not current: desktoptheme/celestial/{path}")

        if not outdated:
            print("Celestial theme assets are up to date.")

        return 1 if outdated else 0

    assets = render_all()

    for relative_path, content in sorted(assets.items()):
        full_path = os.path.join(OUT, relative_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)

        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)

        print(f"desktoptheme/celestial/{relative_path}")

    print(f"\nGenerated {len(assets)} Celestial theme assets.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

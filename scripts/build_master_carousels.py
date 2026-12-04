#!/usr/bin/env python3
"""Prepare active master lecture notes for the shared problem/solution carousel."""

from pathlib import Path
import json
import posixpath
import re

ROOT = Path(__file__).resolve().parents[1]


def prepare_carousels(registry):
    count = 0
    for course in registry["courses"].values():
        for unit in course["units"]:
            for topic in unit["topics"]:
                path = ROOT / topic["file"]
                text = path.read_text(encoding="utf-8")
                problems = len(re.findall(r'class="problem-statement"', text))
                solutions = len(re.findall(r'class="solution-panel(?: solution-visible)?"', text))
                if not problems or problems != solutions:
                    raise ValueError(f"Unpaired problems and solutions in {topic['file']}")
                text = re.sub(r'<script\b[^>]*src="[^"]*/solutions\.js"[^>]*></script>\s*', "", text)
                text = re.sub(r'<p class="solution-instructions">.*?</p>\s*', "", text, flags=re.S)
                text = text.replace('class="solution-panel"', 'class="solution-panel solution-visible"')
                text = text.replace(' data-solution-panel', '')
                text = re.sub(r'\s*style="color:#fff;background-color:#fff"', "", text)
                if "data-lecture-carousel" not in text:
                    text = text.replace('<main class="lecture-notes">', '<main class="lecture-notes" data-lecture-carousel>')
                css = posixpath.relpath("master-documents/lecture-carousel.css", posixpath.dirname(topic["file"]))
                js = posixpath.relpath("master-documents/lecture-carousel.js", posixpath.dirname(topic["file"]))
                if "lecture-carousel.css" not in text:
                    text = text.replace("</head>", f'<link rel="stylesheet" href="{css}">\n</head>')
                if "lecture-carousel.js" not in text:
                    text, replacements = re.subn(
                        r'(<script defer src="https://cdn\.jsdelivr\.net/[^"]*mathjax[^"]*"></script>)',
                        lambda m: f'<script defer src="{js}"></script>\n' + m[1],
                        text, count=1,
                    )
                    if replacements != 1:
                        raise ValueError(f"Missing MathJax script in {topic['file']}")
                path.write_text(text, encoding="utf-8")
                count += 1
    return count


if __name__ == "__main__":
    registry = json.loads((ROOT / "master-documents/curriculum.json").read_text(encoding="utf-8"))
    print(f"Master lecture carousels: {prepare_carousels(registry)}")

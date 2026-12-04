#!/usr/bin/env python3
"""Build named master-course navigation from the shared curriculum registry."""

from html import escape
from pathlib import Path
import json
import posixpath
import re
from build_math101_planning import build_plan
from build_master_carousels import prepare_carousels

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "master-documents/curriculum.json"


def relative(target, source):
    return posixpath.relpath(target, posixpath.dirname(source))


def replace_one(pattern, replacement, text, label):
    text, count = re.subn(pattern, lambda match: replacement(match), text, count=1, flags=re.S)
    if count != 1:
        raise ValueError(f"Missing {label}")
    return text


def build_course(course):
    topics = [(unit, topic) for unit in course["units"] for topic in unit["topics"]]
    slugs = [topic["slug"] for _, topic in topics]
    if len(slugs) != len(set(slugs)):
        raise ValueError(f"Duplicate topic identity in {course['name']}")
    sections = []
    for unit in course["units"]:
        links = "\n".join(
            f'    <li><a href="{relative(topic["file"], course["index"])}">{escape(topic["name"])}</a></li>'
            for topic in unit["topics"]
        )
        sections.append(
            f'<section class="master-unit" id="{unit["slug"]}" aria-labelledby="{unit["slug"]}-heading">\n'
            f'  <h2 id="{unit["slug"]}-heading">{escape(unit["name"])}</h2>\n'
            f'  <ul class="master-topic-list">\n{links}\n  </ul>\n</section>'
        )
    contents = "\n".join(sections)
    index = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(course["name"])} Master Lecture Notes</title>
  <link rel="stylesheet" href="../tsm/styles.css">
  <link rel="stylesheet" href="lecture-notes.css">
</head>
<body>
<main class="lecture-notes">
<nav class="topic-nav" aria-label="Course navigation">
  <a href="../index.html#master-documents">Teaching · Master Documents</a>
  <a href="{relative(course["plan"], course["index"])}">Lecture and assessment plan</a>
</nav>
<p class="series-title">{escape(course["name"])}</p>
<h1>Master Lecture Notes</h1>
<p>Use these named topics, grouped into units, to prepare future quarters. For your current class, use the links under your course on the <a href="../index.html">Teaching page</a>.</p>
{contents}
</main>
</body>
</html>
'''
    (ROOT / course["index"]).write_text(index, encoding="utf-8")

    for unit, topic in topics:
        path = ROOT / topic["file"]
        text = path.read_text(encoding="utf-8")
        all_topics = course["plan"] if course.get("plan_layout") == "topic-pages" else course["index"]
        links = [
            f'<a href="{relative(all_topics, topic["file"])}">All Topics</a>',
        ]
        nav = '<nav class="topic-nav" aria-label="Lecture navigation">' + "".join(links) + "</nav>"
        text = replace_one(r'<nav class="topic-nav"[^>]*>.*?</nav>', lambda _: nav, text, topic["file"])
        text = replace_one(r"<title>.*?</title>", lambda _: f'<title>{escape(topic["name"])} | {escape(course["name"])} Master Lecture Notes</title>', text, "title")
        text = replace_one(r"<h1>.*?</h1>", lambda _: f'<h1>{escape(topic["name"])}</h1>', text, "heading")
        text = re.sub(r'<p class="unit-name">.*?</p>\s*', "", text)
        text = replace_one(r'<p class="series-title">.*?</p>', lambda _: f'<p class="series-title">{escape(course["name"])}</p>', text, "course name")
        text = re.sub(r'<p>These examples follow the .*?60-minute lecture plan</a>.*?</p>\s*', "", text, flags=re.S)
        if "plan_file" in topic:
            text = text.replace(
                relative(course["plan"], topic["file"]) + "#" + topic["slug"],
                relative(topic["plan_file"], topic["file"]),
            )
        path.write_text(text, encoding="utf-8")

    if course.get("plan_layout") == "topic-pages":
        return build_plan(course)

    plan_path = ROOT / course["plan"]
    plan = plan_path.read_text(encoding="utf-8")
    # The detailed MATH 101 plan uses stacked lessons so its example lists
    # remain readable on phones. Other plans retain their assessment tables.
    if '<section class="plan-unit"' in plan:
        articles = {
            slug: article
            for article, slug in re.findall(
                r'(<article\b[^>]*\bdata-topic="([^"]+)"[^>]*>.*?</article>)', plan, flags=re.S
            )
        }
        if set(articles) != set(slugs):
            raise ValueError(f"Plan topics differ from curriculum in {course['plan']}")
        groups = []
        for unit in course["units"]:
            bodies = []
            for topic in unit["topics"]:
                heading = (
                    f'<h3><a href="{relative(topic["file"], course["plan"])}">'
                    f'{escape(topic["name"])}</a></h3>'
                )
                bodies.append(replace_one(r'<h3>.*?</h3>', lambda _: heading,
                                          articles[topic["slug"]], "plan topic heading"))
            groups.append(
                f'<section class="plan-unit" id="{unit["slug"]}" data-unit="{unit["slug"]}">\n'
                f'<h2>{escape(unit["name"])}</h2>\n' + "\n".join(bodies) + '\n</section>'
            )
        plan = replace_one(r'<!-- curriculum-start -->.*?<!-- curriculum-end -->',
                           lambda _: '<!-- curriculum-start -->\n' + "\n".join(groups)
                           + '\n<!-- curriculum-end -->', plan, "unit groups")
        plan_path.write_text(plan, encoding="utf-8")
        return len(topics)
    rows = {
        slug: row
        for row, slug in re.findall(
            r'(<tr\b[^>]*\bdata-topic="([^"]+)"[^>]*>.*?</tr>)', plan, flags=re.S
        )
    }
    if set(rows) != set(slugs):
        raise ValueError(f"Plan topics differ from curriculum in {course['plan']}")
    columns = 4 if course["name"].startswith("TSM") else 3
    groups = []
    for unit in course["units"]:
        group_rows = []
        for topic in unit["topics"]:
            row = rows[topic["slug"]]
            header = (
                f'<th scope="row"><a href="{relative(topic["file"], course["plan"])}">'
                f'{escape(topic["name"])}</a></th>'
            )
            # Keep pre-migration bookmarks functional without visible numbering.
            alias = re.search(r'<span id="topic-\d+"></span>', row)
            if alias:
                header = header.replace('<th scope="row">', '<th scope="row">' + alias.group(0))
            row = replace_one(r'<th scope="row">.*?</th>', lambda _: header, row, "plan topic heading")
            group_rows.append(row)
        groups.append(
            f'<tbody id="{unit["slug"]}" data-unit="{unit["slug"]}">\n'
            f'        <tr class="unit-heading"><th colspan="{columns}" scope="rowgroup">{escape(unit["name"])}</th></tr>\n'
            + "\n".join("        " + row for row in group_rows) + "\n      </tbody>"
        )
    plan = replace_one(r"<tbody\b.*</tbody>", lambda _: "\n      ".join(groups), plan, "unit groups")
    plan_path.write_text(plan, encoding="utf-8")
    return len(topics)


def main():
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    for course in registry["courses"].values():
        count = build_course(course)
        print(f"{course['name']}: {len(course['units'])} named units, {count} named topics")
    print(f"Master lecture carousels: {prepare_carousels(registry)}")


if __name__ == "__main__":
    main()

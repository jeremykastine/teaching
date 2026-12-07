#!/usr/bin/env python3
"""Build the MATH 101 unit overview and its linked topic resources."""

from html import escape
from pathlib import Path
import json
import posixpath
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


def relative(target, source):
    return posixpath.relpath(target, posixpath.dirname(source))


def write(path, content):
    destination = ROOT / path
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content.rstrip() + "\n", encoding="utf-8")


def document(path, title, body):
    css = relative("master-documents/math101/planning.css", path)
    config = relative("tsm/mathjax-config.js", path)
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} | MATH 101</title>
  <link rel="stylesheet" href="{css}">
  <script src="{config}"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/mathjax@4.0.0/tex-mml-chtml.js"></script>
</head>
<body><main>
{body}
</main></body>
</html>
'''


def header(course, unit, topic, path, kind):
    overview = relative(course["plan"], path)
    resources = [
        (topic["plan_file"], "Planned Questions"),
        (topic["file"], "Lecture Notes"),
        (topic["takeaways_file"], course["takeaways_label"]),
        (topic["test_questions_file"], "Potential Test Questions"),
    ]
    links = "\n".join(
        f'  <a href="{relative(target, path)}"'
        + (' aria-current="page"' if target == path else '')
        + f'>{escape(label)}</a>'
        for target, label in resources
    )
    return f'''<header>
<nav class="breadcrumb" aria-label="Planning navigation">
  <a href="{overview}">Lecture and assessment plan</a>
  <a href="{overview}#{unit["slug"]}">{escape(unit["name"])}</a>
</nav>
<p class="eyebrow">MATH 101 · {escape(kind)}</p>
<h1>{escape(topic["name"])}</h1>
<nav class="topic-resources" aria-label="Topic resources">
{links}
</nav>
</header>'''


def examples(article):
    result = []
    for minutes, body in re.findall(r'<li data-minutes="(\d+)">(.*?)</li>', article, re.S):
        match = re.fullmatch(
            r'<strong>(.*?)</strong>\s*(.*?)'
            r'<(?:span|div) class="answer"><strong>Answer:</strong>\s*(.*?)</(?:span|div)>\s*',
            body, re.S,
        )
        if not match:
            raise ValueError("Cannot read a planned question and answer")
        purpose, question, answer = match.groups()
        purpose = re.sub(r"\s*·\s*\d+\s*min\.$", "", purpose)
        result.append((purpose, question, answer))
    if not result:
        raise ValueError("Topic has no planned questions")
    return result


def answer(content):
    return f'<details class="answer-reveal"><summary>Solution</summary><div class="answer">{content}</div></details>'


def test_type_html(question_type, planned, destination, source, heading_level=2):
    """Render one assessment type, including its specification and examples."""
    if not question_type["specifications"] or not question_type["examples"]:
        raise ValueError(f"Incomplete test type: {question_type['slug']}")
    title = f"h{heading_level}"
    subheading = f"h{heading_level + 1}"
    specs = "".join(f"<li>{escape(item)}</li>" for item in question_type["specifications"])
    bodies = []
    for position, number in enumerate(question_type["examples"], 1):
        if isinstance(number, dict):
            question, response = number["question_html"], number["solution_html"]
            provenance = 'authored'
        else:
            if not 1 <= number <= len(planned):
                raise ValueError(f"Invalid example in {question_type['slug']}: {number}")
            _, question, response = planned[number - 1]
            provenance = str(number)
        markup = (
            f'<div class="test-example" data-source-example="{provenance}">'
            f'<{subheading}>Example {position}</{subheading}>'
            f'<div class="question">{question}</div>'
            '<details class="answer-reveal"><summary>Worked solution</summary>'
            f'<div class="answer">{response}</div></details></div>'
        )
        # An example graph may already occur earlier in the same lecture.
        prefix = f"test-{question_type['slug']}-{position}-"
        ids = re.findall(r'\bid="([^"]+)"', markup)
        for identity in ids:
            markup = markup.replace(f'id="{identity}"', f'id="{prefix}{identity}"')
            markup = markup.replace(f'url(#{identity})', f'url(#{prefix}{identity})')
            markup = markup.replace(f'href="#{identity}"', f'href="#{prefix}{identity}"')
        def rebase(match):
            attribute, href = match.groups()
            url = urlsplit(href)
            if url.scheme or url.netloc or href.startswith("#"):
                return match[0]
            target = posixpath.normpath(posixpath.join(posixpath.dirname(source), url.path))
            result = relative(target, destination)
            if url.fragment:
                result += "#" + url.fragment
            return f'{attribute}="{result}"'
        markup = re.sub(r'\b(href|src)="([^"]+)"', rebase, markup)
        bodies.append(markup)
    return (
        f'<section class="potential-test-type" id="test-{question_type["slug"]}" '
        f'data-question-type="{question_type["slug"]}">'
        f'<{title}>{escape(question_type["name"])}</{title}>'
        f'<{subheading}>Problem specifications</{subheading}><ul class="problem-specifications">{specs}</ul>'
        + "\n".join(bodies) + '</section>'
    )


def lecture_review_html(course, topic, record, planned):
    rows = []
    for number, item in enumerate(record["takeaways"], 1):
        rows.append(
            f'<section class="worked-example takeaway-example" data-takeaway="{number}">'
            f'<h3>{escape(item["kind"])}</h3>'
            f'<div class="problem-statement"><p>{escape(item["question"])}</p></div>'
            f'<div class="solution-panel solution-visible"><p>{escape(item["answer"])}</p></div></section>'
        )
    takeaways = (
        '<section class="lecture-review" id="essential-takeaways" data-review-kind="takeaways" '
        'aria-labelledby="takeaways-heading">'
        f'<h2 id="takeaways-heading">{escape(course["takeaways_label"])}</h2>'
        + "\n".join(rows) + '</section>'
    )
    types = "\n".join(
        test_type_html(item, planned, topic["file"], topic["plan_file"])
        for item in record["test_types"]
    )
    tests = (
        '<section class="lecture-review" id="potential-test-questions" data-review-kind="test-types" '
        'aria-labelledby="test-types-heading">'
        '<h2 id="test-types-heading">Potential Test Questions</h2>'
        + types + '</section>'
    )
    return '<!-- lecture-review-start -->\n' + takeaways + "\n" + tests + '\n<!-- lecture-review-end -->'


def build_plan(course):
    data = json.loads((ROOT / course["planning_questions"]).read_text(encoding="utf-8"))
    plan = (ROOT / course["plan"]).read_text(encoding="utf-8")
    extras = []
    for name, label in (("assessments", "Assessment planning"), ("coverage", "Coverage and teaching decisions")):
        match = re.search(rf'<section aria-labelledby="{name}">.*?</section>', plan, re.S)
        if match:
            extras.append(f'<details class="planning-notes"><summary>{label}</summary>{match[0]}</details>')

    groups = []
    all_slugs = []
    for unit in course["units"]:
        topic_links = []
        for topic in unit["topics"]:
            slug = topic["slug"]
            all_slugs.append(slug)
            source = (ROOT / topic["plan_file"]).read_text(encoding="utf-8")
            match = re.search(rf'<article\b[^>]*\bdata-topic="{re.escape(slug)}"[^>]*>.*?</article>', source, re.S)
            if not match:
                raise ValueError(f"Missing planned questions in {topic['plan_file']}")
            article = match[0]
            planned = examples(article)
            if sum(int(x) for x in re.findall(r'<li data-minutes="(\d+)">', article)) != 55:
                raise ValueError(f"Expected 55 minutes of examples in {slug}")
            aliases = re.findall(r'<span id="([^"]+)" aria-hidden="true"></span>', article)
            alias_html = "".join(f'<span id="{escape(alias)}" aria-hidden="true"></span>' for alias in aliases)
            topic_links.append(
                f'<li id="{slug}" data-topic="{slug}">{alias_html}'
                f'<a href="{relative(topic["plan_file"], course["plan"])}">{escape(topic["name"])}</a></li>'
            )
            body = header(course, unit, topic, topic["plan_file"], "Planned Questions") + "\n" + article
            write(topic["plan_file"], document(topic["plan_file"], topic["name"] + " · Planned Questions", body))

            takeaway_rows = []
            for item in data["topics"][slug]["takeaways"]:
                takeaway_rows.append(
                    '<li><p class="question-kind">' + escape(item["kind"]) + '</p>'
                    '<p>' + escape(item["question"]) + '</p>' + answer(escape(item["answer"])) + '</li>'
                )
            body = header(course, unit, topic, topic["takeaways_file"], course["takeaways_label"])
            body += (
                f'\n<section aria-labelledby="takeaways"><h2 id="takeaways">{escape(course["takeaways_label"])}</h2>'
                '<p>Be ready to answer these basic questions about the ideas and procedures, '
                'and solve the short problems quickly. Try each one before opening its answer.</p>'
                '<ol class="question-list takeaways">' + "\n".join(takeaway_rows) + '</ol></section>'
            )
            write(topic["takeaways_file"], document(topic["takeaways_file"], topic["name"] + " · " + course["takeaways_label"], body))

            selected = data["topics"][slug]["test_types"]
            identities = [item["slug"] for item in selected]
            if len(set(identities)) != len(identities):
                raise ValueError(f"Duplicate test type in {slug}")
            test_rows = []
            for question_type in selected:
                test_rows.append(
                    '<li>' + test_type_html(question_type, planned, topic["test_questions_file"], topic["plan_file"], 3) + '</li>'
                )
            body = header(course, unit, topic, topic["test_questions_file"], "Potential Test Questions")
            body += (
                '\n<section aria-labelledby="test-questions"><h2 id="test-questions">Potential Test Questions</h2>'
                '<p>Each question type includes its problem specifications and example questions. '
                'Try the examples before opening their answers.</p>'
                '<ol class="question-list test-questions">' + "\n".join(test_rows) + '</ol></section>'
            )
            write(topic["test_questions_file"], document(topic["test_questions_file"], topic["name"] + " · Potential Test Questions", body))

        groups.append(
            f'<section class="plan-unit" id="{unit["slug"]}" data-unit="{unit["slug"]}">'
            f'<h2>{escape(unit["name"])}</h2><p>{escape(unit["description"])}</p>'
            '<ul class="topic-list">' + "\n".join(topic_links) + '</ul></section>'
        )
    if set(data["topics"]) != set(all_slugs):
        raise ValueError("Planning question topics differ from the curriculum")

    teaching = relative("index.html", course["plan"]) + "#master-documents"
    body = f'''<header>
<p><a href="{teaching}">Teaching · Master Documents</a></p>
<p class="eyebrow">MATH 101 · College Algebra</p>
<h1>Lecture and Assessment Plan</h1>
<p>{len(all_slugs)} one-hour topics in {len(course["units"])} named units. Choose a topic to see its planned questions,
answers, and teaching times, with links to lecture notes, {escape(course["takeaways_label"])},
and potential test questions.</p>
</header>
<!-- curriculum-start -->
''' + "\n".join(groups) + f'''
<!-- curriculum-end -->
<section aria-labelledby="scope"><h2 id="scope">Course scope</h2><p>{escape(course["scope"])}</p></section>
''' + "\n".join(extras) + '\n<footer>Winter 2027 preparation · Jeremy Kastine · MATH 101</footer>'
    write(course["plan"], document(course["plan"], "Lecture and Assessment Plan", body))
    return len(all_slugs)


if __name__ == "__main__":
    registry = json.loads((ROOT / "master-documents/curriculum.json").read_text(encoding="utf-8"))
    print(f"MATH 101: {build_plan(registry['courses']['math101'])} linked topic plans")

#!/usr/bin/env python3
"""Audit the current MATH 101 scope, saved banks, mathematics, and resource links."""
from collections import Counter
import json
from pathlib import Path
import re

from bs4 import BeautifulSoup
import sympy as S
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application

from assessment_content import math101_solving
from export_assessment_batches import improve
from generate_practice_batch import ASSESSMENTS

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "_instructor/assessments/2026-10-30"
COURSE = ROOT / "101"
X, Y = S.symbols("x y")


def polynomial(tex):
    text = re.sub(r"\^\{(-?\d+)\}", r"**(\1)", tex)
    text = text.replace(r"\left", "").replace(r"\right", "").replace(r"\,", "").replace("\\", "")
    assert re.fullmatch(r"[\dxy\s+*().,-]+", text), tex
    return parse_expr(text, local_dict={"x": X, "y": Y},
                      transformations=standard_transformations + (implicit_multiplication_application,))


def fraction(tex):
    assert tex.startswith(r"\frac{"), tex
    groups = []
    offset = len(r"\frac")
    for _ in range(2):
        assert tex[offset] == "{"
        start = offset + 1
        level = 1
        offset += 1
        while level:
            level += (tex[offset] == "{") - (tex[offset] == "}")
            offset += 1
        groups.append(polynomial(tex[start:offset - 1]))
    assert offset == len(tex), tex
    return groups


def verify_new_question(q):
    if q["id"] == "U3-5":
        assert "quotient" in q["prompt"].lower() and "remainder" in q["prompt"].lower()
        dividend, divisor = fraction(q["math"][0])
        quotient, remainder = [polynomial(row["answer"]) for row in q["rows"]]
        assert S.expand(dividend - divisor * quotient - remainder) == 0
        assert S.degree(remainder, X) < S.degree(divisor, X)
        assert [row["points"] for row in q["rows"]] == [14, 6]
    if q["id"] == "M101-linear-system":
        solution = polynomial(q["rows"][0]["answer"])
        assert len(solution) == 2
        equations = [polynomial(lhs) - polynomial(rhs)
                     for lhs, rhs in (text.split("=") for text in q["math"])]
        matrix, vector = S.linear_eq_to_matrix(equations, (X, Y))
        assert matrix.det() != 0
        assert matrix * S.Matrix(solution) == vector
        assert S.linsolve((matrix, vector), X, Y) == S.FiniteSet(S.Tuple(*solution))


def main():
    active = {slug: fn for course, slug, _, fn, _ in ASSESSMENTS if course == "MATH 101"}
    assert set(active) == {"101-unit-1", "101-unit-2", "101-unit-3", "101-final"}
    active["101-diagnostic"] = active["101-final"]
    entries = [a for a in json.loads((BANK / "manifest.json").read_text()) if a["course"] == "MATH 101"]
    assert {e["assessment"] for e in entries} == set(active)
    for entry in entries:
        slug = entry["assessment"]
        records = json.loads((BANK / entry["file"]).with_suffix(".json").read_text())
        assert len(records) == 20
        categories = Counter()
        for record in records:
            variant = record["constructor_variant"]
            regenerated = improve(active[slug](variant), slug, variant)
            if slug.endswith(("final", "diagnostic")):
                regenerated = [math101_solving(variant, record["seed"])
                               if q["id"] == "M101-solving" else q for q in regenerated]
            regenerated = json.loads(json.dumps(regenerated))
            assert {q["id"]: q for q in regenerated} == {q["id"]: q for q in record["questions"]}
            assert sum(r["points"] for q in record["questions"] for r in q["rows"]) == 100
            assert all(q["id"] != "M101-radical" for q in record["questions"])
            if slug.endswith(("final", "diagnostic")):
                assert sum(q["id"] == "M101-linear-system" for q in record["questions"]) == 1
            for q in record["questions"]:
                verify_new_question(q)
                if q["id"] == "M101-solving":
                    categories[q["category"]] += 1
        if categories:
            assert categories == {"radical": 5, "exponential": 5, "logarithmic": 5, "system": 5}
        print(slug, "20 forms: source, scoring, scope, and new-question mathematics verified")

    assignments = json.loads((COURSE / "homework/source/assignments.json").read_text())
    homework = next(a for a in assignments if a["title"] == "Homework 5")
    assert homework["coverage"] == "Sections 5.2-5.6"
    assert sum(len(s["problems"]) for s in homework["sections"]) == 8
    assert all("5.7" not in s["title"] for s in homework["sections"])
    assert any("sqrt" in str(a) for a in assignments if a["title"] == "Chapter 2 Homework")
    assert any("inverse" in str(a).lower() for a in assignments if a["title"] == "Chapter 3 Homework")
    assert {"Chapter 6 Homework", "Chapter 7 Homework"} <= {a["title"] for a in assignments}
    # Independently check the retained Chapter 5 problem data and editorial answers.
    assert S.expand((X + 2) * (X - 1)**2).subs(X, 0) == 2
    assert S.factor(X**3 - 2*X**2 - 2*X + 4) == (X - 2) * (X**2 - 2)
    assert S.div(X**2 + X + 1, X - 1) == (X + 2, S.Integer(3))
    assert S.solve_univariate_inequality((X - 1)/(X + 2) <= 0, X, relational=False) == S.Interval.Lopen(-2, 1)
    assert S.limit((X + 1)/(X - 3), X, 2) == -3
    assert ((X + 1)/(X - 3)).subs(X, 0) == -S.Rational(1, 3)
    assert set(S.solve((X - 2)**2 * ((X - 1)**2 + 1), X)) == {2, 1 + S.I, 1 - S.I}

    for name in ["lecture-notes.html", "class-slides.html", "essentials.html",
                 "lessons/section-5-7-inverses-and-radical-functions.html",
                 "essentials/section-5-7-inverses-and-radical-functions.html"]:
        text = BeautifulSoup((COURSE / name).read_text(), "html.parser").get_text(" ", strip=True)
        assert "Not assigned this quarter" in text, name
    assert next(m for m in json.loads((COURSE / "notes-source/manifest.json").read_text())
                if m["number"] == "5.7")["not_assigned"]
    assert json.loads((COURSE / "slides/coverage.json").read_text())["not_assigned"] == ["5.7"]
    schedule = (COURSE / "schedule.html").read_text()
    assert "5.7" not in schedule and "Unit Test on Chapters 6–7" not in schedule
    assert "Begin Homework 6" in schedule and "Begin Homework 7" in schedule
    assert 'data-date="2026-12-15"' in schedule
    assert "including Chapters 6–7" in schedule
    for pattern in ["*unit-4*"]:
        assert not list((COURSE / "practice-tests").glob(pattern))
        assert not list(BANK.glob("101-" + pattern))

    from urllib.parse import unquote, urlsplit
    checked = 0
    for path in COURSE.rglob("*.html"):
        if "notes-source" in path.parts:
            continue
        page = BeautifulSoup(path.read_text(), "html.parser")
        for tag in page.select("a[href],link[href],script[src],img[src]"):
            target = tag.get("href", tag.get("src"))
            url = urlsplit(target)
            if url.scheme or url.netloc or not url.path:
                continue
            assert (path.parent / unquote(url.path)).is_file(), (path.relative_to(ROOT), target)
            checked += 1
    print("Homework scope, omitted-topic labels, canceled-test removal, and", checked, "local resource links verified.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Verify master planning resources and optionally exercise every lecture carousel."""

from collections import Counter
from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import unquote, urlsplit
import argparse
import json
import posixpath
import re

from build_math101_planning import examples

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids = []
        self.resources = []
        self.elements = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.elements.append((tag, attrs))
        if "id" in attrs:
            self.ids.append(attrs["id"])
        for key in ("href", "src"):
            if key in attrs:
                self.resources.append(attrs[key])

    def count(self, tag=None, class_name=None):
        return sum(
            (tag is None or name == tag)
            and (class_name is None or class_name in attrs.get("class", "").split())
            for name, attrs in self.elements
        )


def verify(inventory=None, browser=False, browser_executable=None):
    registry = json.loads((ROOT / "master-documents/curriculum.json").read_text())
    math = registry["courses"]["math101"]
    questions = json.loads((ROOT / math["planning_questions"]).read_text())
    known = set(inventory or [])
    known.update(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file())
    notes = [
        topic["file"]
        for course in registry["courses"].values()
        for unit in course["units"] for topic in unit["topics"]
    ]
    pages = {math["plan"], *(course["index"] for course in registry["courses"].values()), *notes}
    totals = Counter()
    notes_counts = {}
    overview = (ROOT / math["plan"]).read_text()
    assert '<ul class="examples">' not in overview, "Questions must be on topic pages"
    for unit in math["units"]:
        assert unit["description"] in overview
        for topic in unit["topics"]:
            for field in ("plan_file", "takeaways_file", "test_questions_file"):
                pages.add(topic[field])
                assert (ROOT / topic[field]).is_file(), topic[field]
            assert 'id="' + topic["slug"] + '"' in overview
            article = re.search(r'<article\b.*?</article>', (ROOT / topic["plan_file"]).read_text(), re.S)[0]
            planned = examples(article)
            assert sum(map(int, re.findall(r'<li data-minutes="(\d+)">', article))) == 55
            totals["planned examples"] += len(planned)
            takeaways = Page((ROOT / topic["takeaways_file"]).read_text())
            assert takeaways.count("details", "answer-reveal") == len(questions["topics"][topic["slug"]]["takeaways"])
            totals["essential takeaways"] += takeaways.count("details", "answer-reveal")
            candidates = Page((ROOT / topic["test_questions_file"]).read_text())
            types = questions["topics"][topic["slug"]]["test_types"]
            for question_type in types:
                assert 5 <= len(question_type["examples"]) <= 10, question_type["slug"]
                authored = [e for e in question_type["examples"] if isinstance(e, dict)]
                assert len({e["question_html"] for e in authored}) == len(authored), question_type["slug"]
                for example in authored:
                    assert example["coverage"], question_type["slug"]
                    assert example["solution_html"].count("<p>") >= 2, question_type["slug"]
            assert candidates.count(class_name="potential-test-type") == len(types)
            assert candidates.count("details", "answer-reveal") == sum(len(t["examples"]) for t in types)
            totals["potential test types"] += len(types)
            totals["potential test examples"] += sum(len(t["examples"]) for t in types)
            note = Page((ROOT / topic["file"]).read_text())
            assert note.count(class_name="takeaway-example") == len(questions["topics"][topic["slug"]]["takeaways"])
            assert note.count(class_name="potential-test-type") == len(types)
            markup = (ROOT / topic["file"]).read_text()
            assert markup.index('id="essential-takeaways"') < markup.index('id="potential-test-questions"')
            assert markup.index('id="essential-takeaways"') > markup.rindex('class="worked-example"', 0, markup.index('id="essential-takeaways"'))
    for name in notes:
        text = (ROOT / name).read_text()
        page = Page(text)
        count = page.count(class_name="problem-statement")
        assert count and count == page.count(class_name="solution-panel"), name
        assert count == page.count(class_name="solution-visible"), name
        assert "data-lecture-carousel" in text and "lecture-carousel.js" in text, name
        assert "/solutions.js" not in text and "Double-click or double-tap" not in text, name
        nav = re.search(r'<nav class="topic-nav"[^>]*>(.*?)</nav>', text, re.S)[1]
        assert "<a " not in nav and "All Topics" not in text, name
        assert "series-title" not in text and "unit-name" not in text, name
        if name.startswith("master-documents/math101/"):
            assert "<h1>MAT 101 - " in text, name
            assert 'data-course="math101"' in text, name
            before_problem = text.split('<section class="worked-example"', 1)[0]
            assert "Assessment coverage" not in before_problem and "Overview" not in before_problem, name
        notes_counts[name] = count
        totals["lecture examples"] += count
    parsed = {name: Page((ROOT / name).read_text()) for name in pages}
    for name, page in parsed.items():
        assert len(page.ids) == len(set(page.ids)), ("Duplicate IDs", name)
        assert page.count("h1") == 1, name
        for href in page.resources:
            url = urlsplit(href)
            if url.scheme or url.netloc:
                continue
            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(url.path))) if url.path else name
            assert target in known, ("Broken local resource", name, href)
            if url.fragment and target in parsed:
                assert unquote(url.fragment) in parsed[target].ids, ("Broken anchor", name, href)
    print(f"PASS: {len(notes)} lecture notes; {len(math['units'])} planning units; " + "; ".join(f"{n} {label}" for label, n in totals.items()))
    if browser:
        verify_browser(math, notes_counts, browser_executable)


def verify_browser(math, notes_counts, browser_executable=None):
    from playwright.sync_api import sync_playwright

    class QuietHandler(SimpleHTTPRequestHandler):
        def log_message(self, *_):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}/"
    try:
        with sync_playwright() as pw:
            chromium = pw.chromium.launch(executable_path=browser_executable)
            context = chromium.new_context()
            # Exercise the local interaction independently of CDN availability.
            context.route(re.compile(r"https?://(?!127\.0\.0\.1)"), lambda route: route.abort())
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            for name, count in notes_counts.items():
                page.goto(base + name)
                page.wait_for_selector("main[data-carousel-ready]")
                kinds = page.locator(".lecture-slide").evaluate_all("(slides) => slides.map(s => s.dataset.slideKind)")
                assert kinds.count("problem") == count == kinds.count("solution"), name
                assert all(kinds[i + 1] == "solution" for i, kind in enumerate(kinds) if kind == "problem"), name
                assert page.locator(".lecture-slide:visible").count() == 1, name
                assert page.locator(".carousel-previous").first.is_disabled(), name
                first = kinds.index("problem")
                page.get_by_label("Jump to slide").select_option(str(first))
                assert page.locator(".lecture-slide:visible").get_attribute("data-slide-kind") == "problem"
                if name.startswith("master-documents/math101/"):
                    page.locator(".lecture-slide:visible .problem-statement").evaluate("e => e.dataset.pairTest = 'original'")
                    bounds = page.locator(".lecture-slide:visible .problem-statement").bounding_box()
                page.locator(".carousel-next").first.click()
                active = page.locator(".lecture-slide:visible")
                assert active.get_attribute("data-slide-kind") == "solution", name
                assert active.locator(".solution-panel").evaluate("(p) => getComputedStyle(p).color") != "rgb(255, 255, 255)", name
                if name.startswith("master-documents/math101/"):
                    assert active.locator(".problem-statement").get_attribute("data-pair-test") == "original", name
                    assert active.locator(".solution-heading").inner_text() == "Solution", name
                    assert active.evaluate("e => getComputedStyle(e).borderTopWidth") == "0px", name
                    after = active.locator(".problem-statement").bounding_box()
                    assert all(abs(bounds[key] - after[key]) < 1 for key in ("width", "height")), name
                page.locator(".carousel-previous").first.click()
                assert page.locator(".lecture-slide:visible").get_attribute("data-slide-kind") == "problem"
                page.locator(".carousel-next").first.focus()
                page.keyboard.press("ArrowRight")
                assert page.locator(".lecture-slide:visible").get_attribute("data-slide-kind") == "solution"
                assert page.evaluate("new Set([...document.querySelectorAll('[id]')].map(n=>n.id)).size === document.querySelectorAll('[id]').length"), name
                assert page.evaluate("""() => [...document.querySelectorAll('[clip-path]')].every(n => {
                  const m = n.getAttribute('clip-path').match(/^url\\(#([^)]*)\\)$/);
                  return !m || document.getElementById(m[1]);
                })"""), name
                page.get_by_label("Jump to slide").select_option(str(len(kinds) - 1))
                assert page.locator(".carousel-next").first.is_disabled(), name
                page.reload()
                assert page.get_by_label("Jump to slide").input_value() == str(len(kinds) - 1), name
                if name.endswith("/linear-functions.html"):
                    page.set_viewport_size({"width":390,"height":844})
                    page.get_by_label("Jump to slide").select_option(str(first))
                    assert page.locator(".carousel-next").first.is_visible()
                    page.set_viewport_size({"width":1280,"height":900})
            page.goto(base + math["plan"])
            assert page.locator(".plan-unit").count() == len(math["units"])
            page.locator(".topic-list a").first.click()
            assert page.locator(".lesson-plan .examples > li").count() > 0
            for label in ("Lecture Notes", math["takeaways_label"], "Potential Test Questions"):
                link = page.get_by_role("navigation", name="Topic resources").get_by_role("link", name=label, exact=True)
                response = context.request.get(base + posixpath.normpath(posixpath.join(posixpath.dirname(urlsplit(page.url).path.lstrip("/")), link.get_attribute("href"))))
                assert response.status == 200, label
            page.get_by_role("link", name=math["takeaways_label"], exact=True).click()
            page.locator(".answer-reveal summary").first.click()
            assert page.locator(".answer-reveal[open]").count() == 1
            page.get_by_role("link", name="Potential Test Questions", exact=True).click()
            page.locator(".answer-reveal summary").first.click()
            assert page.locator(".answer-reveal[open]").count() == 1
            assert not errors, errors
            chromium.close()
        print("PASS: every carousel advances problem → solution, supports Previous and keyboard controls, keeps unique graph IDs, restores slide bookmarks, and opens planning resources.")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--path-inventory", type=Path)
    parser.add_argument("--browser", action="store_true")
    parser.add_argument("--browser-executable", help="Optional path to an installed Chromium executable")
    args = parser.parse_args()
    known = json.loads(args.path_inventory.read_text()) if args.path_inventory else None
    verify(known, args.browser, args.browser_executable)

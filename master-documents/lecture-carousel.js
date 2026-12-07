/* Present every worked example as a problem slide followed by its solution. */
(() => {
  "use strict";
  const main = document.querySelector("main[data-lecture-carousel]");
  if (!main || main.dataset.carouselReady) return;

  function element(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  }

  function copyContext(source, prefix) {
    const copy = source.cloneNode(true);
    const ids = new Map();
    for (const node of [copy, ...copy.querySelectorAll("[id]")]) {
      if (node.id) {
        ids.set(node.id, prefix + node.id);
        node.id = prefix + node.id;
      }
    }
    for (const node of [copy, ...copy.querySelectorAll("*")]) {
      for (const attr of [...node.attributes]) {
        let value = attr.value.replace(/url\(#([^)]+)\)/g, (whole, id) =>
          ids.has(id) ? "url(#" + ids.get(id) + ")" : whole);
        if (["aria-labelledby", "aria-describedby"].includes(attr.name)) {
          value = value.split(/\s+/).map(id => ids.get(id) || id).join(" ");
        } else if (value.startsWith("#") && ids.has(value.slice(1))) {
          value = "#" + ids.get(value.slice(1));
        }
        if (value !== attr.value) node.setAttribute(attr.name, value);
      }
    }
    return copy;
  }

  const carousel = element("div", "lecture-carousel");
  carousel.setAttribute("role", "region");
  carousel.setAttribute("aria-roledescription", "carousel");
  carousel.setAttribute("aria-label", "Lecture problems and solutions");
  const stage = element("div", "lecture-stage");
  stage.id = "lecture-slides";
  const slides = [];
  const questionPairs = [];
  let problemNumber = 0;
  let pending = [];

  function slide(kind, part = "lecture") {
    const node = element("section", "lecture-slide");
    node.dataset.slideKind = kind;
    node.dataset.lecturePart = part;
    node.setAttribute("role", "group");
    node.setAttribute("aria-roledescription", "slide");
    node.hidden = true;
    slides.push(node);
    stage.append(node);
    return node;
  }

  function flushOverview() {
    if (!pending.some(node => node.nodeType === Node.ELEMENT_NODE
        || (node.nodeType === Node.TEXT_NODE && node.textContent.trim()))) {
      pending = [];
      return;
    }
    const panel = slide("overview");
    panel.append(...pending);
    pending = [];
  }

  function addExample(node, number, part = "lecture") {
    const solution = node.querySelector(".solution-panel");
    const problem = node.querySelector(".problem-statement");
    if (!problem || !solution) throw new Error("A lecture example has no paired problem and solution");
    const questionSlide = slide("problem", part);
    if (node.id) questionSlide.id = node.id;
    for (const child of [...node.childNodes]) {
      if (child !== solution) questionSlide.append(child);
    }
    const solutionSlide = slide("solution", part);
    const math101 = main.dataset.course === "math101";
    solution.classList.add("solution-visible");
    solution.removeAttribute("style");
    if (math101) {
      // Move the same rendered question between its two slides. Independently
      // typesetting two copies can subtly change formula height or wrapping.
      const block = element("div", "slide-question");
      block.append(...questionSlide.childNodes);
      questionSlide.append(block);
      const copy = copyContext(block, part + "-fallback-" + number + "-");
      solutionSlide.append(copy, element("p", "solution-heading", "Solution"));
      questionPairs.push({questionSlide, solutionSlide, block, copy});
    } else {
      const context = element("div", "solution-context");
      for (const child of [...questionSlide.children]) {
        if (!child.classList.contains("slide-label")) {
          context.append(copyContext(child, part + "-solution-" + number + "-"));
        }
      }
      solutionSlide.append(context);
    }
    solutionSlide.append(solution);
    node.remove();
    return questionSlide;
  }

  const heading = main.querySelector("h1");
  if (!heading) return;
  let contentStarted = false;
  for (const node of [...main.childNodes]) {
    if (node === heading) {
      contentStarted = true;
      continue;
    }
    if (!contentStarted) continue;
    if (node.matches?.("nav.topic-nav")) continue;
    if (node.matches?.("nav.bottom-nav,footer")) {
      flushOverview();
      if (node.matches("nav.bottom-nav")) node.remove();
      continue;
    }
    if (node.matches?.(".lecture-review")) {
      flushOverview();
      const before = slides.length;
      if (node.dataset.reviewKind === "takeaways") {
        [...node.querySelectorAll(".takeaway-example")].forEach((example, index) => {
          addExample(example, index + 1, "takeaways");
        });
      } else if (node.dataset.reviewKind === "test-types") {
        [...node.querySelectorAll(".potential-test-type")].forEach((type, index) => {
          const panel = slide("test-type", "test-types");
          panel.append(type);
        });
      }
      if (slides.length > before) slides[before].id = node.id;
      node.remove();
      continue;
    }
    if (!node.matches?.(".worked-example")) {
      pending.push(node);
      continue;
    }
    flushOverview();
    problemNumber += 1;
    addExample(node, problemNumber);
  }
  flushOverview();
  if (!slides.length) return;

  let current = 0;
  const select = element("select", "slide-select");
  select.setAttribute("aria-label", "Jump to slide");
  const prefixes = {"lecture":"Lecture Slide ", "takeaways":"Essential Takeaway Slide ", "test-types":"Potential Test Question "};
  const counts = {"lecture":0, "takeaways":0, "test-types":0};
  slides.forEach((panel, index) => {
    const part = panel.dataset.lecturePart;
    const label = prefixes[part] + (++counts[part]);
    panel.dataset.slideLabel = label;
    panel.setAttribute("aria-label", label);
    const option = element("option", "", label);
    option.value = String(index);
    select.append(option);
  });
  const buttons = [];
  function controls() {
    let bar = main.querySelector("nav.topic-nav");
    if (!bar) {
      bar = element("nav");
      main.prepend(bar);
    }
    bar.className = "topic-nav lecture-topbar";
    const previous = element("button", "carousel-previous", "Previous");
    const next = element("button", "carousel-next", "Next");
    for (const button of [previous, next]) {
      button.type = "button";
      button.setAttribute("aria-controls", stage.id);
    }
    previous.addEventListener("click", () => show(current - 1, true, true));
    next.addEventListener("click", () => show(current + 1, true, true));
    buttons.push({previous, next});
    bar.replaceChildren(previous, select, next);
    return bar;
  }
  function show(index, updateHash = true, scroll = false) {
    current = Math.max(0, Math.min(slides.length - 1, index));
    for (const pair of questionPairs) {
      const target = slides[current] === pair.solutionSlide ? pair.solutionSlide : pair.questionSlide;
      if (pair.block.parentNode !== target) {
        const previous = pair.block.parentNode;
        pair.copy.replaceWith(pair.block);
        previous.prepend(pair.copy);
      }
    }
    slides.forEach((panel, position) => { panel.hidden = position !== current; });
    select.value = String(current);
    for (const {previous, next} of buttons) {
      previous.disabled = current === 0;
      next.disabled = current === slides.length - 1;
    }
    if (updateHash) history.replaceState(null, "", "#slide-" + (current + 1));
    if (scroll) {
      const header = main.querySelector(".lecture-header");
      if (carousel.getBoundingClientRect().top < header.getBoundingClientRect().bottom) {
        carousel.style.scrollMarginTop = (header.getBoundingClientRect().height + 12) + "px";
        carousel.scrollIntoView({block:"start"});
      }
    }
  }
  select.addEventListener("change", () => show(Number(select.value)));
  main.addEventListener("keydown", event => {
    if (event.altKey || event.ctrlKey || event.metaKey
        || event.target.closest("input,textarea,select,[contenteditable]")) return;
    const moves = {ArrowRight:current + 1, ArrowLeft:current - 1, Home:0, End:slides.length - 1};
    if (Object.hasOwn(moves, event.key)) {
      event.preventDefault();
      show(moves[event.key]);
    }
  });
  const bar = controls();
  const header = element("header", "lecture-header");
  heading.before(header);
  header.append(heading, bar);
  carousel.append(stage);
  const bottomNav = main.querySelector("nav.bottom-nav,footer");
  main.insertBefore(carousel, bottomNav || null);
  main.dataset.carouselReady = "true";
  const bookmark = location.hash.match(/^#slide-(\d+)$/);
  let initial = bookmark ? Number(bookmark[1]) - 1 : 0;
  if (!bookmark && location.hash) {
    const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    const targetSlide = target?.closest(".lecture-slide");
    if (targetSlide) initial = slides.indexOf(targetSlide);
  }
  show(initial, false);
})();

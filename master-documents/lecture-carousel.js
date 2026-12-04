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
  let problemNumber = 0;
  let overviewNumber = 0;
  let pending = [];

  function slide(kind, label, part = "lecture") {
    const node = element("section", "lecture-slide");
    node.dataset.slideKind = kind;
    node.dataset.slideLabel = label;
    node.dataset.lecturePart = part;
    node.setAttribute("role", "group");
    node.setAttribute("aria-roledescription", "slide");
    node.hidden = true;
    node.append(element("p", "slide-label", label));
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
    overviewNumber += 1;
    const headings = pending.filter(node => node.matches?.("h2,h3"));
    const label = overviewNumber === 1 ? "Overview" : (headings[0]?.textContent || "Key ideas");
    const panel = slide("overview", label);
    panel.append(...pending);
    pending = [];
  }

  function addExample(node, number, part = "lecture") {
    const solution = node.querySelector(".solution-panel");
    const problem = node.querySelector(".problem-statement");
    if (!problem || !solution) throw new Error("A lecture example has no paired problem and solution");
    const questionLabel = part === "takeaways" ? "Essential Takeaway " + number : "Problem " + number;
    const solutionLabel = part === "takeaways" ? questionLabel + " · Answer" : "Solution " + number;
    const questionSlide = slide("problem", questionLabel, part);
    if (node.id) questionSlide.id = node.id;
    for (const child of [...node.childNodes]) {
      if (child !== solution) questionSlide.append(child);
    }
    const solutionSlide = slide("solution", solutionLabel, part);
    const context = element("div", "solution-context");
    for (const child of [...questionSlide.children]) {
      if (!child.classList.contains("slide-label")) {
        context.append(copyContext(child, part + "-solution-" + number + "-"));
      }
    }
    solution.classList.add("solution-visible");
    solution.removeAttribute("style");
    solutionSlide.append(context, solution);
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
          const panel = slide("test-type", "Test Type " + (index + 1) + " · " + type.querySelector("h2").textContent, "test-types");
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
  const status = element("p", "carousel-status");
  status.setAttribute("aria-live", "polite");
  status.setAttribute("aria-atomic", "true");
  const select = element("select", "slide-select");
  select.setAttribute("aria-label", "Jump to slide");
  const groupNames = {"lecture":"Lecture", "takeaways":"Essential Takeaways", "test-types":"Potential Test Questions"};
  const groups = new Map();
  slides.forEach((panel, index) => {
    panel.setAttribute("aria-label", (index + 1) + " of " + slides.length + ": " + panel.dataset.slideLabel);
    const option = element("option", "", (index + 1) + " · " + panel.dataset.slideLabel);
    option.value = String(index);
    const part = panel.dataset.lecturePart;
    if (!groups.has(part)) {
      const group = element("optgroup");
      group.label = groupNames[part];
      groups.set(part, group);
      select.append(group);
    }
    groups.get(part).append(option);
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
    bar.append(previous, select, next, status);
    return bar;
  }
  function show(index, updateHash = true, scroll = false) {
    current = Math.max(0, Math.min(slides.length - 1, index));
    slides.forEach((panel, position) => { panel.hidden = position !== current; });
    status.textContent = "Slide " + (current + 1) + " of " + slides.length + " · " + slides[current].dataset.slideLabel;
    select.value = String(current);
    for (const {previous, next} of buttons) {
      previous.disabled = current === 0;
      next.disabled = current === slides.length - 1;
      next.title = current < slides.length - 1 ? "Next: " + slides[current + 1].dataset.slideLabel : "End of lecture";
    }
    if (updateHash) history.replaceState(null, "", "#slide-" + (current + 1));
    if (scroll) {
      const bar = main.querySelector(".lecture-topbar");
      if (bar.getBoundingClientRect().bottom < heading.getBoundingClientRect().bottom) return;
      carousel.scrollIntoView({block:"start"});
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
  controls();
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

# Master course documents

Identify every topic by name and group topics into named units. The suggested teaching order is the order in the curriculum registry; it is not a topic identifier. Units also have names rather than numbers.

The shared curriculum.json registry defines the topic names, stable descriptive slugs, canonical lesson files, unit membership, and suggested sequence for TSM and MATH 101. Use the same names in lesson headings, contents pages, planning documents, and future homework or test-coverage references.

Edit curriculum.json when changing names, units, or the suggested order. Edit lesson content directly in the descriptive HTML files. For TSM, maintain the corresponding topic rows in the linked winter-2027 plan. For MATH 101, edit each topic's planned questions in its plan_file, and maintain its Essential Takeaways and potential-test-example selections in math101/planning-questions.json. Then run this command from the repository root:

    python scripts/build_master_navigation.py

The builder regenerates the contents pages and synchronizes lesson headings, unit labels, previous/next links, and plan unit groups. It preserves the TSM plan descriptions and assessment columns. A new TSM topic requires both a lesson file and a matching plan row with a data-topic attribute equal to the topic's slug.

## MATH 101 planning

The lecture and assessment plan is a unit overview with descriptions and linked topic names. Each topic has separate Planned Questions, Lecture Notes, Essential Takeaways, and Potential Test Questions pages. The curriculum records all four paths, so links follow the same topic identities and unit order. Keep old plan anchors on the overview for existing bookmarks.

The topic's plan_file contains the full planned-example article, including exact questions, worked solutions, graphs, and teaching times. These articles are edited directly and preserved by the builder. Use a div.answer for a worked solution containing paragraphs or graphs. Essential Takeaways contains conceptual questions, procedures, and short problems, all with explained responses. Each test_types entry in planning-questions.json defines a potential question type, its specifications, and five to ten examples. An integer example references the planned-question list; an authored example contains question_html, solution_html, and a coverage note. Separate review pages and the ending lecture sections are generated from this shared content.

The bank has six examples for each of 80 types: the original planned example and five varied companions. Companion parameters, exact algebra checks, and graph construction are in scripts/math101_example_bank.py (requires SymPy). After changing that source, run python scripts/math101_example_bank.py before the navigation builder. It updates companion records while retaining original planned-example references and maintained takeaway explanations. Do not replace case coverage with numerical copies of one pattern. Include signs, boundary cases, domain restrictions, exceptional solution sets, and actual graph/table data whenever the specifications call for them.

## Lecture carousels

All active master lecture notes use lecture-carousel.js and lecture-carousel.css. Keep each original worked-example section with its problem-statement and solution-panel. MATH 101 starts immediately with the first problem; assessment coverage and opening overviews stay out of the lecture presentation. On its paired solution slide, preserve the question's content, styling, graph size, and position, and add only a plain Solution label and its fully worked explanation beneath it. Do not add a box, background, or frame around the question or slide. Apply this same rule to Essential Takeaways. TSM may retain its overview slides and existing presentation. MATH 101 ends with alternating Essential Takeaway question/solution slides, followed by one slide per potential test-question type with its specifications and five to ten fully worked examples.

Use one regular text size throughout each lecture. The first line is the course label and topic name, with MAT 101 as the displayed College Algebra label. The next line contains only Previous, the slide selector, and Next. Do not add All Topics links, slide-count status text, numbered problem/solution labels, or bottom navigation. The flat dropdown uses Lecture Slide 1, Lecture Slide 2, and so on; Essential Takeaway Slide 1, Essential Takeaway Slide 2, and so on; and Potential Test Question 1, Potential Test Question 2, and so on. Each section numbers its own slides, including both question and answer slides.

Solutions remain readable in the static fallback and in print. The navigation builder prepares all active master notes for the carousel; retired numbered URLs remain redirects.

The older numbered lesson URLs are compatibility redirects. Link to descriptive lesson files and named plan anchors in new material.

Problem and question numbers, homework-assignment numbers, test numbers, course numbers, and calendar labels remain available. This master-document policy does not renumber current-quarter courses.

## Shared policies

Attendance, absences, participation extra credit, and makeup oral quizzes are in `attendance-and-participation.html`. Grading and weekly homework check-ins are in `class-policies.html`. Keep these as separate policy documents and link both from the Master Documents section of the Teaching page.

## Master test specifications

`test-specifications.html` is the controlling specification for future master-document TSM 098/099 and MATH 101 assessments. Keep general rules first, course instructions second, and instructor-defined named test plans last. Link it from the Teaching page's Master Documents section. Statistics is outside this document's scope.

Store formatting, scoring, versioning, verification, PDF packaging, and question-selection instructions here. Keep detailed problem construction rules and worked examples in the lecture documents' Potential Test Questions sections. Named test selections link directly to descriptive question-type anchors and record counts, eligible pools, mixtures, weights, and any explicit exceptions. Never reuse exact examples as generated test items. No new named master-test selection plans have been approved yet; do not infer them from proposed unit groupings or historical question maps.

The MATH 101 topic lookup links to the ending Potential Test Questions sections. Maintain these links when topic identities change. TSM master lecture pages do not yet contain Potential Test Question specifications; author those as the instructor defines new TSM test plans rather than treating lecture examples as approved pools.

Retain `docs/algebra-test-format.md`, `docs/test-presentation.md`, `tsm/specifications/TSM_Test_Specs.md`, and the two MATH 101 assessment specification files for background and existing current-quarter materials. Do not silently use their old banks as future master-test coverage. Do not regenerate existing tests solely to adopt the new document.

# Master course documents

Identify every topic by name and group topics into named units. The suggested teaching order is the order in the curriculum registry; it is not a topic identifier. Units also have names rather than numbers.

The shared curriculum.json registry defines the topic names, stable descriptive slugs, canonical lesson files, unit membership, and suggested sequence for TSM and MATH 101. Use the same names in lesson headings, contents pages, planning documents, and future homework or test-coverage references.

Edit curriculum.json when changing names, units, or the suggested order. Edit lesson content directly in the descriptive HTML files. For TSM, maintain the corresponding topic rows in the linked winter-2027 plan. For MATH 101, edit each topic's planned questions in its plan_file, and maintain its Essential Takeaways and potential-test-example selections in math101/planning-questions.json. Then run this command from the repository root:

    python scripts/build_master_navigation.py

The builder regenerates the contents pages and synchronizes lesson headings, unit labels, previous/next links, and plan unit groups. It preserves the TSM plan descriptions and assessment columns. A new TSM topic requires both a lesson file and a matching plan row with a data-topic attribute equal to the topic's slug.

## MATH 101 planning

The lecture and assessment plan is a unit overview with descriptions and linked topic names. Each topic has separate Planned Questions, Lecture Notes, Essential Takeaways, and Potential Test Questions pages. The curriculum records all four paths, so links follow the same topic identities and unit order. Keep old plan anchors on the overview for existing bookmarks.

The topic's plan_file contains the full planned-example article, including exact questions, answers, graphs, and teaching times. These articles are edited directly and preserved by the builder. Essential Takeaways contains basic conceptual questions, procedure questions, and short prototypical problems with answers. Each test_types entry in planning-questions.json defines a potential question type, its problem specifications, and one-based example references into the planned-question list. The separate review pages and the ending sections of the lecture notes are generated from this shared content.

## Lecture carousels

All active master lecture notes use lecture-carousel.js and lecture-carousel.css. Keep each original worked-example section with its problem-statement and solution-panel. The carousel presents the problem first, then its solution on the next slide, keeping any introductory or explanatory material as overview slides. MATH 101 notes end with alternating Essential Takeaway question/answer slides, followed by one slide per potential test-question type containing its specifications and examples.

Use one regular text size throughout each lecture. The first line is the course label and topic name, with MAT 101 as the displayed College Algebra label. The next line contains only Previous, the slide selector, and Next. Do not add All Topics links, slide-count status text, numbered problem/solution labels, or bottom navigation. The flat dropdown uses Lecture Slide 1, Lecture Slide 2, and so on; Essential Takeaway Slide 1, Essential Takeaway Slide 2, and so on; and Potential Test Question 1, Potential Test Question 2, and so on. Each section numbers its own slides, including both question and answer slides.

Solutions remain readable in the static fallback and in print. The navigation builder prepares all active master notes for the carousel; retired numbered URLs remain redirects.

The older numbered lesson URLs are compatibility redirects. Link to descriptive lesson files and named plan anchors in new material.

Problem and question numbers, homework-assignment numbers, test numbers, course numbers, and calendar labels remain available. This master-document policy does not renumber current-quarter courses.

## Shared policies

Attendance, absences, participation extra credit, and makeup oral quizzes are in `attendance-and-participation.html`. Grading and weekly homework check-ins are in `class-policies.html`. Keep these as separate policy documents and link both from the Master Documents section of the Teaching page.

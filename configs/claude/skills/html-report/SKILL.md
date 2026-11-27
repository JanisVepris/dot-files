---
name: html-report
description: Builds a beautiful, dark-mode, Saltz-branded HTML document (a report, explainer, summary, status update, proposal, comparison, incident write-up or one-pager) that a non-technical reader understands in a few minutes. Animated flow diagrams, step-by-step walkthroughs, what-if simulators, charts, tabs, tooltips, sortable tables. Use whenever the user runs /html-report, or asks for an HTML report, document, write-up, explainer, visual summary or "a page I can send to people", even if they do not say "HTML".
---

# HTML report

Make one self-contained `.html` file. Dark background, Saltz colors, short, and very visual:
diagrams, charts, motion, and parts the reader can click to see how something works.
The reader may not be technical. They should get the main point in 30 seconds and the
full story in about 5 minutes.

Files in this skill (paths relative to this skill's folder):
- `assets/example-body.html`: markup for every component, plus the chart, diagram and simulator API. Read this.
- `assets/shell.html`: styles, icons, motion and behaviour. Do not read or edit it; the build script uses it.
- `scripts/build.py`: joins your body with the shell and checks it.

## 1. Ask what to make

If the user gave no description with the command, ask once, in one short message, then wait:

> What document do you want? Tell me:
> 1. **Topic**: what it is about. Point me to anything to base it on (files, a PR, a branch, a Metabase question, numbers, notes).
> 2. **Reader**: who reads it (e.g. developers, ops team, management, a restaurant).
> 3. **Goal**: what the reader should know or do after reading.

If the user already described it, skip this and start. Find missing facts yourself
(files, git, tools) before you ask. Ask at most 2 follow-up questions, and only for
things you cannot find or reasonably assume.

## 2. Collect the facts

Read the sources before you write. Use the tools you have: files, `git log`/`git diff`, `gh`,
Metabase, logs, the user's notes. Sources can change while you work (a branch gets
committed, a PR opens), so check the current state before you write about it.

Every number and claim comes from a source. A polished page makes people trust what it
says, so an invented number does real damage. If you estimate, write "estimate". If
something is unknown, say so. Put a small `Source:` line under charts and tables with key numbers.

## 3. Plan

Before you write HTML, decide:

- **Main message**: one sentence. It becomes the TL;DR headline.
- **Reader**: what they already know, and the words they use. Use the project's glossary
  terms if the project has a glossary.
- **Sections**: 3 to 6. Each answers one question the reader has. Make headings carry the
  message in about 8 words or fewer, so a reader who only skims the headings still gets the
  story ("Late deliveries dropped by 41%", not "Results").
- **No open work unless the user asks for it.** Leave out work that is not done: to-dos, open
  items, "still open", unfinished parts, next steps, follow-ups, open questions, action items,
  known gaps and future work. This applies to whole sections and also to TL;DR bullets,
  callouts, checklists, future timeline items and table rows with a status like "Planned",
  "Waiting" or "Blocked". Add them only when the user asks, or when that work is the topic
  ("make a plan for X", "what is left on X").
- **A visual for each section**: pick it from the table below. The section starts with it,
  and the text under it explains what the reader sees. The build script warns about a
  section that is only text.
- **Something to click**: if the page explains how something works (a process, a rule, a
  calculation, a change), plan at least one part the reader uses: a diagram walkthrough, a
  Before/After switch, or a what-if simulator. Readers understand a rule faster when they
  can try it.

| Content | Component |
|---|---|
| 2 to 4 headline numbers | stat tiles (`.stats`), `.hl` on the most important one. The numbers count up |
| A process or flow | flow steps (`.flow`) for the short version, `.hl` on the step that changed. Under them, a flow diagram (`data-diagram`) for the full picture: boxes, arrows, branches; click a box for its detail |
| Who does what (restaurant, Saltz, warehouse, a system) | flow diagram with `lanes` |
| How something works, step by step | flow diagram with a `tour`: Play walks the reader through it |
| What changed in a process | flow diagram with `states` (`["Before", "After"]`), `badge: "New"` on new boxes |
| A rule or a calculation ("what happens if …") | what-if simulator (`data-whatif`): sliders, choices and switches with live results |
| A screen in an app that changed | screen mock (`figure.mock`), `.new` on the new part, `data-tip` on parts to explain them |
| Dates, history (a plan only when the user asks) | timeline (`.timeline`) |
| Old vs new, before vs after | compare (`.compare`); for a process, a diagram with `states` |
| Options to choose from | decision card (`.decision`), recommended option marked. If numbers drive the choice, put a simulator above it |
| Many rows to look up | sortable table + filter (`table.data.sortable`) |
| Ranking or comparing amounts | bar chart (`data-chart="bars"`), `hl` on the item that matters |
| Change over time | line chart (`data-chart="line"`) |
| Parts of a whole | split bar (`data-chart="split"`). Never a pie chart |
| Progress to a goal | meter (`.meter`) |
| State of items | pills (`.pill.good/.warn/.bad/.info`), always icon + word |
| Key note, warning, tip | callout (`.callout.info/.good/.warn/.bad/.tip`) |
| A technical term | term tooltip (`.term` with `data-tip`) |
| Detail most readers skip | collapsible (`details.more`) |
| Several views of one thing | tabs (`.tabs`) |
| A to-do list, only when the user asks for one | checklist (`.checklist`), markup in the example's top comment |
| A few facts (owner, dates, scope) | key facts (`dl.facts`) |
| Something no component can show | inline SVG with `var(--…)` colors, plus a small script for behaviour (see Build) |

## 4. Write for a busy, non-technical reader

- **Answer first.** The TL;DR has the main message plus at most 3 one-line bullets.
  A reader who stops there must still have the point.
- **Short.** Sentences of 20 words or fewer. Paragraphs of 3 sentences or fewer. Cut
  anything that does not serve the main message. Move deep detail into a collapsible.
- **Plain words.** "The app", not "the frontend client". Explain each technical term the
  first time with a term tooltip, or leave it out. Show code, class names and file paths
  only to a technical reader, and then inside a collapsible or a code block.
- **Numbers with meaning.** Compare each number with something (last month, the goal) and
  say what it means: "94% on time, up from 88%, close to the 95% goal".
- **Active voice, real subjects.** "The warehouse scans each box", not "Each box is scanned".
- **Say when.** For a change, say its status and when it affects the reader
  (live now, in review, planned for a date).

## 5. Build

1. Read `assets/example-body.html`. Copy the patterns you need from it.
2. Write your body file to a temp folder (your scratchpad if you have one). It holds
   everything inside `<main>`: the hero, the TL;DR and your sections. Write `{{TITLE}}` where the
   example does; the build fills it.
3. Pick the folder. Every document goes in `~/reports/<topic>/`. `<topic>` is a short
   kebab-case name for the subject (`lot-transfers`, `delivery-routes`). List `~/reports/`
   first, and reuse a folder that already covers the topic. Use another place only if the
   user names one.
4. Build the page:
   ```
   python3 <this-skill>/scripts/build.py <body.html> ~/reports/<topic>/<YYYY-MM-DD>-<short-slug>.html --title "<title>"
   ```
   The script makes the folder. It prints warnings: bad JSON, unknown boxes or icons in a
   diagram, unknown names in a formula, a section that is only text, flow steps without a
   diagram, `h2` without `id`, leftover placeholders, hard-coded colors, a file outside
   `~/reports/<topic>/`. Fix each one and build again.
5. To change the page later, edit the body file and build again. If the body file is gone,
   edit the output file directly.

Body rules (the example's top comment has the details):
- No date of when the page was made: not in the hero, the top bar, the footer or anywhere
  else. Dates that belong to the story (when a change went live, a deadline) stay.
- Every `h2` gets an `id` and an `.h-num` (01, 02, …). The contents menu builds itself from them.
- Icons come from the shell's icon set (`<svg><use href="#i-check"/></svg>`). No emoji.
- Diagrams: use the flow diagram, flow steps, timeline, compare or screen mock components, or
  inline SVG with `var(--…)` colors. No images from the web.
- Prefer the existing components. If the page needs something they cannot do, add a
  `<style>` block at the top of the body (only `var(--…)` colors) and one `<script>` at the end
  of the body, wrapped in `addEventListener('DOMContentLoaded', () => { … })`, because the
  shell's own script runs after the body. No libraries from the web.

### Motion

The shell animates the page for you. Sections rise in as the reader scrolls, stat numbers
count up, bars grow, lines draw, split bars fill, diagram arrows flow, and the highlighted
path in a diagram carries a moving dot. You write no code for this.

Use motion freely when it shows something: direction (an order moving through the steps),
change (Before → After), cause and effect (move a slider, see the result). For your own
animation, put `@keyframes` in the body `<style>` block. The shell turns all motion off for
readers who ask for reduced motion, so every visual must also make sense when it stands still.

### Design rules

The shell already holds the design. Keep to it:

- **Dark only.** Never add a light theme or light backgrounds.
- **Colors: only the shell's CSS variables.** They are the Saltz app palette on a dark base.
- **Lime (`--lime`) marks the one thing that matters most** in a view: the key stat, the
  changed step, the main path in a diagram, the recommended option, the highlighted bar. Lime everywhere means nothing
  stands out.
- **Status colors mean state only** (good, warn, bad, info). Always pair them with an icon or a word,
  so color-blind readers and grey printouts still work.
- **Chart series order is fixed**: `c1` lime, `c2` blue, `c3` orange, then `c-other` grey. These
  were checked to stay apart for color-blind readers on the dark surface. More than 3 series:
  fold the rest into "Other", or split into several charts.
- **Space.** Keep the generous gaps. Do not cram components side by side.

## 6. Check it in Chrome

Look at the page before you hand it over. Code that looks right can still render wrong.

1. The Chrome extension cannot open `file://` pages, so serve the output folder on localhost
   (run it in the background; pick another port if 8765 is busy):
   `python3 -m http.server 8765 --bind 127.0.0.1 --directory ~/reports/<topic>`
2. Open `http://127.0.0.1:8765/<file>.html` in a new tab with the Claude in Chrome tools.
3. Read console errors. Scroll top to bottom with screenshots. Parts fade in when they
   scroll into view, so wait about 1 second after each scroll before the screenshot. Look for
   overflow, overlaps, empty charts, cut labels, walls of text and `Chart error` text. Use
   each interactive part once: hover one chart, click each tab, press each diagram's Play and
   its Before/After switch, click one box, move each simulator slider and switch. To jump,
   use `scrollTo({top: y, behavior: 'instant'})`, because the page scrolls smoothly and a
   screenshot can catch it moving.
4. Phone width. The window often cannot be resized, so run this with the JavaScript tool
   (replace `<file>`). It loads the page in a 390px frame and returns what is too wide:
   ```js
   document.documentElement.innerHTML = '<body style="margin:0;background:#444;display:flex;justify-content:center"><iframe id=f src="/<file>.html" style="width:390px;height:100vh;border:0"></iframe></body>';
   const f = document.getElementById('f');
   await new Promise(r => f.onload = r);
   [...f.contentDocument.querySelectorAll('.doc *')].filter(e => e.getBoundingClientRect().right > 391 && !e.closest('.table-wrap, .dg-scroll')).map(e => e.className).slice(0, 10)
   ```
   An empty list means nothing is too wide. Take one or two screenshots of the frame too.
   On a phone a diagram turns top-to-bottom, or scrolls sideways inside its own box. Both are fine.
5. After each fix, build again and reload the tab (`location.reload()`). Going to the same
   URL with only a new `#hash` does not reload the page.
6. When done, stop the server and close the tab.

If the Chrome tools are not available, skip this step and tell the user the page was not
checked in a browser.

## 7. Hand it over

1. Open the file in the user's browser with `open <path>`. Always do this.
2. Reply with the path, one sentence on what the document shows, and these questions:
   - Do they want changes?
   - If the Artifact tool is available: do they want it saved as a Claude artifact too
     (a private page on claude.ai that they can share)?
3. If they say yes to the artifact, publish the built `.html` file with the Artifact tool,
   with `icon: "report"` and a one-sentence `description`. Publish the page as it is. It is
   dark only on purpose, so do not add a light theme. Give the user the link. After a later
   change, build again and publish the same file path again, so the link stays the same.

Publish or send the page anywhere else only if the user asks.

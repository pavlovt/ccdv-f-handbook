<img src=".github/banner.png" alt="CCDV-F Study Handbook: three volumes, 1,016 questions" width="100%">

Markdown sources for the three-volume study handbook for the **Claude Certified Developer – Foundations (CCDV-F)** exam, plus two listening editions (one aligned to CCDV-F and one standalone model-agnostic developer handbook), and the scripts that build them into EPUB and into the pages of the website.

Read the books online: <https://pavlovt.github.io/projects/ccdv-f-handbook/>. Every chapter is a page there, and each book is an EPUB to download.

| Folder | Book | Contents |
|---|---|---|
| `vol1/` | *A Study Handbook for the CCDV-F Exam* | 12 chapters across the eight exam domains, chapter questions, a 53-question mock exam, answer keys, glossary, resources |
| `vol2/` | *Volume II — Depth in the Heavy Domains* | 5 advanced chapters, a 60-question advanced mock exam, answer keys |
| `vol3/` | *Volume III — Twelve Advanced Mock Exams* | 12 full-length exams of 53 questions each, answer keys, results guide |
| `audio/` | *The Listening Edition* | Volume I from model choice to evaluation, retold for developers as about seven and a half hours of narration for a phone's read-aloud voice, with an extra part on prompting for developers and examples for senior developers and team leads in every part: no tables, code or questions, and a spoken recap after each part |
| `ai-dev-audio/` | *Engineering with Models and Agents* | Standalone, model-agnostic developer listening handbook across twelve parts (model economics, developer prompting, in-app prompts, retrieval and memory, workflows and agents, tools and MCP, team coding-agent operations, security, evaluation, shipping model features, code review and approval, and a long part for team leads on AI-augmented engineering teams): about five hours of plain narration using Claude as the primary example alongside OpenAI, Gemini and open-weight contrasts |

1,016 questions in total, every one checked against its answer key by `preflight.py`.

Study compilation built from public documentation. Not affiliated with or endorsed by Anthropic.

## Layout

```
style.css            shared stylesheet for all the books
build.py             builds the EPUBs into dist/
website.py           writes the books as pages into a checkout of the website
preflight.py         checks questions against answer keys, and that the listening edition can be read aloud
volN/meta.yaml       title page, EPUB metadata, output file name
volN/cover.png       cover image (optional)
volN/src/NN-*.md     one file per chapter, exam or answer key
volN/web.json        for the website: each page's description, and which listening parts stay out of search engines
audio/               the CCDV-F listening edition, same structure
ai-dev-audio/        the standalone developer listening handbook, same structure
dist/                build output (not committed)
```

The two-digit prefix sets a file's position in the book; it is the build order, not the chapter number. Every file starts with a `# ` heading, and each `# ` heading becomes one EPUB chapter. The table of contents shows `#` and `##` headings.

## Building

Requires [pandoc](https://pandoc.org/installing.html) 2.9 or later and Python 3.

```
python build.py              # all five books
python build.py vol2         # one volume
python build.py audio        # the CCDV-F listening edition
python build.py ai-dev-audio # the standalone developer listening handbook
python build.py --check      # run preflight first; stop if it finds defects
```

## The website

```
python website.py <folder of pavlovt.github.io>
```

It writes a contents page for each book and a page for each chapter into `projects/ccdv-f-handbook/` of the website's repository, in the layout of the site's documentation, with a Markdown copy of each page, `llms.txt`, and the pages' lines in the site's `sitemap.xml`. It renders the text with pandoc, checks that no link it wrote is broken, and publishes nothing: commit and push the website's repository to publish.

A page's description for search engines is in the book's `web.json`, keyed by the chapter's file name. A new chapter needs a `description` there (answer keys get one by themselves). A part of a listening book that only retells another chapter has `"index": false` and a `counterpart`: the page is kept out of search engines and links to the chapter that has the subject in full. A part with content of its own is indexed like any other page.

## Question and answer-key format

Questions are written as a bold ID followed by the stem, then the options:

```
**E1.6** Which TWO statements are correct? **(Select TWO)**

-   A. ...
-   B. ...
```

(Volume I chapter questions keep their options inline in one paragraph: `A. ... B. ... C. ...`.)

Answer-key entries live in files whose heading begins `# Answer Key`:

```
**E1.6 — A and C.** *(Applications and Integration)* Explanation...
```

ID prefixes: `Q<ch>.<n>` Volume I chapters, `M<n>` Volume I mock, `V<ch>.<n>` Volume II chapters, `A<n>` Volume II mock, `E<exam>.<n>` Volume III.

## Checking

```
python preflight.py          # exit code 0 = no defects
```

It reports questions without a key entry (and the reverse), duplicate IDs, keyed letters that aren't among the options, answer counts that don't match the **(Select TWO/THREE)** marker, domain labels that differ from the question's `## Section N — Domain` heading, and explanations that call a keyed-correct option wrong. It warns when the correct letters in one file are unbalanced.

In `audio/` and `ai-dev-audio/` it reports anything a read-aloud voice cannot say well: tables, lists, code, markup, web addresses, symbols, bare code file names, visual references, shouted all-caps emphasis words and abbreviations a voice reads badly (such as repo, regex or CI). It also fails when the listening time stated in `meta.yaml` is more than about twenty minutes away from the real length. It also checks metadata, level-1 headings, word count and listening time.

## Editing conventions

- After reordering options, remap every by-letter reference in the explanation ("B is wrong because…"). This was the most common defect while the books were written.
- Keep correct letters balanced within each chapter or exam, and check it with `preflight.py`, not by eye.
- Prices appear only in clearly dated tables; general reasoning uses symbols, so it survives price changes.
- Recompute every calculation question independently after changing any figure it depends on.
- Keep calculation questions in the chapters. The mock exams have none: they ask for the decision and the reason.
- Keep the correct option about as long as the wrong ones, and put the extra detail in the explanation. Otherwise the length gives the answer away.
- When a fact changes in Volume I chapters 6 to 12, change it in `audio/` too. There, write headings and plain paragraphs only, spell out prices and identifiers as words, and never refer to something the listener would have to see. The listener is a software developer: give each new idea a developer example (what was asked, what went wrong, what to ask instead) beside the everyday story.
- Don't edit the same file from two places at once; commit after each set of changes.

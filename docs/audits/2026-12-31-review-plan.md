# Review plan 2026-12-31: Gemini's audit, the listening edition and the developer handbook

Reviewed: commits dc2f612 (Gemini's audit report), df014ec (its changes to `audio/` and `preflight.py`) and abf2a04 (the new book `ai-dev-audio/`).
Goal: check what Gemini did, fix what is wrong, and make both listening books as useful as possible for senior developers and team leads.
Previous audit: `docs/audits/2026-12-31.md` (Gemini).

## What I read before writing this plan

- Gemini's audit report, in full.
- Every line Gemini added to `audio/src/` (170 changed lines, about 4,700 words).
- All ten files of `ai-dev-audio/src/` (26,892 words), in full.
- `preflight.py`, `build.py`, `README.md`, both `meta.yaml` files.
- Volume one, chapters 6, 9 and 10, for the facts the new text depends on: prices, cache multipliers, retirement notice, effort and cache, thinking billing, Ultracode, permission modes.

Not yet read in full: the parts of `audio/src/` that were written before Gemini's change (about 58,000 words). They are read part by part in step 3 below.

## Verdict on Gemini's work

The work is sound. `preflight.py` passes on all five books, the Ultracode addition matches volume one line by line, and the numbers I checked in the new book agree with volume one (cache read at one tenth, one twentieth and one fortieth; the twenty to one gap between Sonnet and Haiku; the router break-even at half; one point four attempts at seventy percent; eleven times the output). The audit's claim of zero factual breaks holds for everything I checked.

The weaknesses are in structure and listening quality, not in facts.

## Findings

Each has an ID, so the final report can say what happened to it.

### Errors

- R-1 · `ai-dev-audio/src/05…:135` — the recap says "the five loop rules" and then lists six. The section above has five.
- R-2 · `ai-dev-audio/src/02…:81-83` — the review bot story disagrees with the same story in `audio/src/02…:151-162` and with the prices. The cached guidelines cost about a dollar a day, not "pennies a day", and the lock file makes a review cost a little over four times as much, not five.
- R-3 · `ai-dev-audio/src/06…:53` — "several newest models restrict forced tool selection altogether" is broader than volume one, which says that forcing a tool fails with manual extended thinking and skips the thinking step with adaptive thinking.
- R-4 · `preflight.py:1-20` — the usage text still names one listening book and does not mention the new checks.

### Structure

- R-5 · `audio/src/02…09` — Gemini appended its 18 new sections at the end of each part, after the story that was written as the part's ending ("A whole run, from beginning to end", "The habits, in short", "Where the border really is", "The circle closes") and just before the recap. The listener hears the closing story and then two or three unrelated sections. Each new section has a natural home earlier in its part.
- R-6 · `ai-dev-audio/src/` — six stories are told twice inside the same three hour book: the timestamp that broke the cache (parts one and four), the build made green (twice in part four), the deploy tool (twice in part five), the stale documentation (twice in part three), the review bot benchmark (twice in part eight), the drift at step seven (twice in part eight). The second telling adds little.

### Listening quality

- R-7 · `ai-dev-audio/src/` — much of the book is written as compressed lists inside one sentence: a colon followed by eight to fourteen items, chains of semicolons, "First… Second… Third… Fourth… Fifth" in one paragraph. That reads on paper and is lost by ear. The worst are `05…:113`, `05…:129`, `08…:61`, `09…:53` and `02…:109`. `preflight.py` cannot see this.
- R-8 · `ai-dev-audio/src/` — words that a phone voice reads badly: "stderr", "regex", "repo", "ID", "CI", "OS", "UTC", "CPU", "A B testing". The CCDV-F edition avoids nearly all of them.
- R-9 · both books — `lang: en-GB` with American spelling ("behavior", "optimize", "summarize") beside a few British words in `audio/`. Gemini noted it and left it. The language tag picks the reading voice, so the tag and the spelling should agree.
- R-10 · `preflight.py` — the listening time in `meta.yaml` and `README.md` is written by hand and can go stale (Gemini's A-4). Nothing checks it.

### Gaps for senior developers and team leads

- R-11 · `ai-dev-audio/src/10…` — part nine is the shortest part (1,904 words) and it is the one a team lead needs most. Missing: which work to hand to an agent and which not, a rollout plan for a team, budgets and who pays, ownership when an agent's change causes an incident, review capacity as the real limit, estimates and planning, hiring and interviews, licences and audit trail, documentation as infrastructure for agents.
- R-12 · both books — little for the senior engineer's own work: testing a design before building it, decision records, the playbook for a large migration (pilot, then script, then fan out), using an agent during an incident with read-only access, checking tests that a model wrote (mutation testing, property tests), and the choice between building a harness and buying one.
- R-13 · `audio/src/` — Gemini's new sections are shorter and more abstract than the rest of the book. Most have no story with the three steps the README asks for: what was asked, what went wrong, what to ask instead.

## Plan

1. Save this plan (this file).
2. Fix the errors R-1 to R-4.
3. `audio/`: read each part in full, move Gemini's sections to where they belong (R-5), give each one a concrete developer story (R-13), fix anything else found on the way, and add examples for senior developers and team leads where the part has none (R-12). The exam facts stay as they are.
4. `ai-dev-audio/`: merge the six repeated stories (R-6), rewrite the list-shaped paragraphs as spoken prose (R-7), replace the words a voice reads badly (R-8), and add senior-level sections to parts one to eight (R-12).
5. `ai-dev-audio/` part nine: extend it to a full part for team leads (R-11).
6. `preflight.py`: update the usage text, check the listening time in `meta.yaml` against the word count (R-10), and flag the abbreviations from R-8 so they do not come back.
7. Settle spelling and language tag (R-9): keep the American spelling that both books already use almost everywhere and set `lang: en-US`, changing the handful of British words in `audio/`.
8. Update the word counts and hours in `README.md` and both `meta.yaml` files, run `preflight.py` and `build.py` on all five books, and commit.
9. Append the results to this file: what was done for each finding, and what was not.

## What I will not change

- The exam facts, prices and limits in `audio/`, except where a check against volume one shows a mistake.
- Volumes one to three.
- The covers.

## Is Fable on medium effort enough?

Yes for this job. The work is careful reading, checking facts against volume one and writing plain prose, not deep multi-step reasoning. What limits it is the amount of text (about 90,000 words), which is why the plan goes part by part and commits after each book. Higher effort would be worth it only for a separate task: checking every exam fact in `audio/` against the current public documentation instead of against volume one.

## Results

Done on 2026-12-31. Final check: `python preflight.py` reports 0 defects in all five books, and both listening books build.

| Book | Before | After |
|---|---|---|
| `audio/` | 63,272 words, 7.0 hours | 68,971 words, 7.7 hours |
| `ai-dev-audio/` | 26,892 words, 3.0 hours | 33,444 words, 3.7 hours |

### By finding

- R-1 fixed: the recap of part four in `ai-dev-audio/` no longer announces five loop rules and lists six.
- R-2 fixed: the review-bot numbers in `ai-dev-audio/` part one now follow from the prices given.
- R-3 fixed: the claim about forcing a tool in `ai-dev-audio/` part five now says what volume one says.
- R-4 fixed: the usage line of `preflight.py` names `ai-dev-audio`.
- R-5 fixed: all 18 sections Gemini added to `audio/` were taken from the end of their parts and placed where the subject is discussed. Each recap was rewritten to match.
- R-6 fixed: the six stories told twice in `ai-dev-audio/` are told once, with a pointer at the second place.
- R-7 partly fixed: the paragraphs in `ai-dev-audio/` that were lists in disguise were rewritten as spoken prose. The sections I did not rewrite are still denser than the listening edition; they pass preflight but are harder to follow by ear.
- R-8 fixed: abbreviations a voice reads badly were replaced, and preflight now rejects them (stderr, stdout, regex, repo, ID, OS, CI, PR, UI and a few more).
- R-9 fixed: both books are `lang: en-US`, and the British spellings in the text were changed.
- R-10 fixed: preflight fails when the listening time in `meta.yaml` is more than 0.3 hours from the real length. Both descriptions and the README were updated.
- R-11 fixed: part nine of `ai-dev-audio/` grew from about 1,700 to about 4,300 words, with eight new sections for team leads.
- R-12 fixed: new sections for senior developers and team leads in every part of both books (list below).
- R-13 fixed: every one of Gemini's 18 sections in `audio/` was rewritten in the voice of the book around a concrete developer story.

### New sections

`audio/`: The bill that nobody could explain (part one); Four people and one prompt (part three); The number in the meeting (part eight); The morning after (part seven). The other team-lead material sits inside rewritten sections: When more agents make the work slower, Reviewing code that a model wrote, The fifteenth server, One house, several craftspeople, The server that changed in June.

`ai-dev-audio/`: A budget with an owner, Rate limits are capacity planning, Test the design before you build it, One change in four hundred files, A prompt change is a release, A tool is an interface with a version, What the organization decides, Work that you did not watch, A threat model in thirty minutes, When it has already happened, How big is a real difference?, and in part nine: What to hand over and what to keep, The first ninety days, The queue in front of the reviewer, Who is responsible when the agent was wrong, Documentation that agents read, Hiring when everybody has an assistant, Estimates, plans and promises, Licenses, data and the audit trail.

### What was checked and what was not

- Read in full: every part of `audio/` and of `ai-dev-audio/`, and Gemini's audit.
- Checked against volume one: prices, cache ratios, the Ultracode paragraph, forced tool choice, tool search in Claude Code, and the arithmetic in the examples of part one.
- Not checked: the exam facts of `audio/` against the current public documentation. They were compared with volume one only.
- Not done: nobody has listened to the result with a read-aloud voice. Preflight checks symbols and structure, not rhythm.
- One correction to my own text: a forward reference in part two of `audio/` promised a passage on worktrees in part six that volume one does not support; it was removed.

### Two new parts in the developer handbook

Added on request after the review, as v1.6.0. `ai-dev-audio/` now has eleven parts, 40,530 words, about 4.5 hours.

- Part four, Retrieval, Knowledge, and Memory: when a search is needed at all, cutting and indexing, search by meaning and by words, reranking, query rewriting, freshness, permissions on retrieved text, measuring the search apart from the answer, memory about a user, and why training is rarely the way to teach facts.
- Part ten, Shipping a Model Feature to Users: whether a model is needed, designing for wrong answers, levels of freedom, waiting, failure of the provider, the door to a human, feedback, rollout in the shadow, cost per user, and what the rest of the company is told.

The former parts four to eight are now five to nine, and the part for team leads is part eleven. Cross-references were checked by search; the files were renamed with `git mv`.

### A part on code review and approval

Added on request as v1.7.0. Part eleven, Code Review and Approval: People, Machines, and Who Signs. Review material existed only in pieces (parts one, two and nine, and the team part); none of it answered who reviews and who approves. The team part is now part twelve and points back to the new part.

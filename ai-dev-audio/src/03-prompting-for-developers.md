# Part Two. Prompting for Developers

Two developers sit in the same office, work on the same online shop, and open the same coding assistant on Tuesday morning with the same bug.

The first developer types, "Fix the login bug." The assistant searches for login, opens eleven files, spots something suspicious in session handling, rewrites part of the check, adds error handling, and reports success. The diff looks neat. The tests pass. They ship it, and on Wednesday customers still get kicked out, except now some get kicked out right in the middle of checkout.

The second developer types something different. "Since last Thursday's release, some users are sent back to login about an hour after signing in. It happens in Safari and not Chrome. I suspect token renewal, though I have not confirmed it. First reproduce this with a failing test. Then find the root cause and explain it to me before changing any code."

It took one minute longer to type. It saved an entire day.

In this part we focus on how you prompt a coding assistant at your own desk, whether that assistant is Claude Code, Codex, Cursor, Gemini or another tool. Part three will turn around and examine prompts buried inside your application code. Every section here follows the same pattern: a request that sounds completely normal, what silently goes wrong, and what experienced developers ask instead.

## Why code is a special case

Three facts separate prompting for software from prompting for ordinary prose.

The first is wonderful news: code can be executed. If someone asks a model for a short essay, only a human can judge it. If you ask for a function, a compiler, type checker or test suite tells you objectively in seconds whether it passes. Surprisingly many developers waste that advantage and rely on reading diffs by eye.

The second is dangerous news: wrong code looks exactly as polished as right code. Sloppy human code carries subtle smells, like rushed names, uneven formatting and half finished comments, which whisper to reviewers to slow down. Model output arrives neatly indented with thoughtful variable names and confident comments even when it solves the wrong problem or breaks an invariant silently. Your visual alarm bells no longer work reliably.

The third is that your repository itself is part of the prompt. The assistant reads your files and mirrors what it sees. If your codebase has three patterns for database access because two survived from an unfinished migration, the assistant picks one at random unless you explicitly tell it which one is current.

Every strong developer prompt leans on the first fact to guard against the second, and clarifies the third.

## The bug report you would like to receive

Think about the bug reports you hate getting from teammates. "The export is broken." Which export? For which user? Since when? What happens instead? You reply with five questions before opening an editor. Yet many developers turn straight to their coding agent and write, "The export is broken, fix it."

A coding agent rarely stops to ask five questions. It reads the export module and looks for something that could plausibly be wrong. In any codebase older than six months, there is always something that could look wrong. The agent fixes that real minor quirk, calls the task done, and leaves your actual outage untouched.

Give the assistant the same bug report you wish testers sent you: what someone did, what they expected, what happened with the exact error text copied rather than summarized, when it started alongside what shipped then, and how to reproduce it. For example: "Exporting orders as a spreadsheet fails for our largest customer while small customers succeed. The request dies after thirty seconds with a gateway timeout. It began right after we added the delivery status column. Here is the exact error log. Reproduce it with the fifty thousand order seed script in the tools folder."

Notice how much detective work that paragraph performs without guessing the answer. Largest customer means volume. Thirty seconds points toward a proxy timeout. The new column hints at an extra query per row. You narrowed an entire repository down to one corner.

## The bandage and the wound

Here is the single most common bug prompt trap. A log says the program tried to read a customer name, and the customer was null. You paste the stack trace and say, "Fix this."

The shortest path to making the error vanish is adding a null check that substitutes an empty string. One line, green tests, problem silenced. The assistant followed your words faithfully.

Yet why was the customer null? In your domain, an order without a customer should be impossible. Somewhere in the nightly import, orders are landing before their customer record exists. Yesterday you had a loud exception on one admin screen. Today you quietly emit blank invoices until accounting discovers them at month end.

Block the bandage in your prompt. "Treat this error as a symptom, not the bug. Find out how an order can exist without a customer and show me where it happens. Do not add a null check unless you can explain why null is valid here."

You can reuse that sentence shape everywhere. Do not catch an exception unless you can name what handles it. Do not raise a timeout unless you know why the work takes that long. Do not add a retry unless you can explain why a second attempt should succeed. And ask for the diagnosis before the patch: "Give me the root cause in three sentences with file evidence, then wait." Checking a wrong theory takes thirty seconds; reverting a wrong refactor takes thirty minutes.

## Your theory is contagious

Experienced engineers form a hypothesis within ten seconds, and then accidentally poison the assistant by presenting the hypothesis as fact. "The product page is slow because the cache is broken. Fix the cache."

Now the assistant hunts for flaws inside the cache. Every cache can be improved, so it delivers a plausible rewrite. Meanwhile the real culprit is two hundred tiny queries per page load, and a clever cache only hides the problem until the next flush takes your database down.

Share your theory, because your intuition is valuable, and explicitly label it as a theory. "The product page takes four seconds. I suspect the cache, though I have not measured. Measure where the time actually goes first, show me the numbers, and tell me whether they support or contradict my guess."

Apply the same skepticism when asking factual questions about code. "Does our payment client retry failed charges?" invites a fluent guess based on how typical payment clients behave. Add, "Open the file before answering, and name the exact function and line where it happens." Concrete citations turn a guess into something you can confirm in ten seconds.

## The feature with ten holes

You type, "Add an export for the customer list." It sounds clear until you count the missing decisions. Which file format? Which columns? All customers or only the filtered view? Who has permission to download personal data? What happens with two hundred thousand rows: streaming, background job, or timeout? Which time zone? How do names with commas escape? What about a name starting with an equals sign that spreadsheets treat as a formula? What does an empty export return?

The assistant will not stop and announce ten missing decisions. It delivers a working feature where seven guesses happen to fit and three quietly conflict with your product.

Close those holes without writing a novel using one of two moves.

First, flip the direction and ask to be interviewed. "I want to add a customer list export. Before writing code, inspect how this application works today and ask me only the questions whose answers would change what you build." Let the assistant uncover the gaps, answer them concisely, have it write the settled specification into a short file, and then start a fresh session to implement from that specification. The fresh session sees only your settled decisions, not the rejected branches of the interview.

Second, point to a good sibling inside your own codebase. "Build this following the invoice export: same permission guard, same background job runner, same date formatting. Columns are name, email, city and last order date, scoped to the active filter, with no new dependencies." That sentence, "do it like this one," may be the highest leverage phrase in developer prompting. Just make sure you point to your cleanest modern sibling, not the oldest hack in the repository.

## Test the design before you build it

The most expensive mistakes a senior engineer makes are not in code. They are in the design that forty pull requests are then built on. A coding assistant is very good at testing a design, and most people never ask it to, because they open the tool only when it is time to type.

The request that does not work is this one. "Here is my design for the new notification service. What do you think?" You get three compliments and two suggestions about naming. The model is agreeable by default, and you asked for an opinion.

Ask for an attack instead, and give it something to attack with. "Here is the design, and here are the numbers. Two million notifications a day, with peaks of three hundred a second, and a promise that nobody gets the same message twice. You are the engineer who will be on call for this in a year. Describe the three incidents most likely to wake you, with the sequence of events that leads to each one. Then tell me which part of the design you would change first, and what that change would cost." Now the answer is about a queue that fills up when the email provider is slow, and about a message that was sent while its confirmation was lost.

Two more questions earn their place in every design review. The first is, "What is the simplest design that meets these numbers, and what would I give up compared with mine?" Quite often you find that the simple one is enough for the next two years. The second is, "Which decisions here are hard to reverse once real data exists?" That one tells you where to spend your own careful hours, and where you can afford to be wrong.

When the design has survived, ask for one last thing, a decision record of half a page. What we chose, which alternatives we looked at, why we rejected them, and what would make us think again. It takes the assistant a minute, because the whole discussion is still in the conversation. In a year, when somebody asks why the service uses a queue here, the answer exists. The next agent that works in this repository can read it too, and that keeps it from helpfully undoing your decision.

## Say where the work ends

You ask to fix a rounding bug in discounts. You receive the rounding fix, plus the function split into three helpers, a new discount class, renamed variables, updated comments in an unrelated file and a configuration flag nobody requested. Now your reviewer stares at four hundred lines instead of four, and the tiny mistake in the actual fix hides in plain sight.

Some models eagerly over engineer and polish nearby code; others follow instructions literally. Either way, state explicitly where the work stops. "Fix only the rounding bug in discount calculation. Do not rename symbols, restructure modules or modify other files except its test. If you spot other issues along the way, list them at the end and leave them untouched." That last clause keeps what the assistant noticed valuable without polluting your pull request.

Watch the flip side too. Modern literal models will not guess unstated polish. If you want empty states, sorting, filters and keyboard navigation, name them plainly. And mind polite phrasing: "Could you suggest improvements for this function?" asks for a list, not an edit. Say plainly whether you want a proposal or a code change.

## Old code that nobody understands

Deep in every mature codebase lives a nine hundred line function written fourteen years ago with zero tests. Ask an agent to "refactor this so it is clean and readable," and you receive twelve gorgeous functions with textbook names. Two weeks later, island shipments are underpriced by three euros, because line six hundred and forty had a bizarre seasonal postal code rule that looked accidental and got simplified away.

Refactoring means changing structure without changing behavior. When behavior is undocumented, nobody can tell whether a rewrite preserved it.

Split legacy refactors into three distinct steps. First, discovery only: "Read this function and list every business rule it implements, flagging anything that looks unusual or accidental. Change nothing." Bring that list to the teammate who knows the domain best. Second, characterization tests: "Write tests that lock down what this function actually does today, quirky rules included. Do not fix suspected bugs yet; record current behavior and point them out." Third, restructure incrementally: "Now refactor in small steps, running the tests after each step without modifying the tests. If a test fails, revert the step and tell me why." Whenever possible, replay ten thousand real historical orders through old and new versions side by side and demand zero differences. Fix real bugs later in a separate commit so structure and behavior never tangle.

## One change in four hundred files

Sooner or later a senior engineer owns a change that is simple in each place and large in total. Replace the old logging library. Move every handler to the new way of checking permissions. Four hundred files.

The request that goes wrong is the obvious one. "Migrate the whole repository to the new permission check." The agent starts well. Around file sixty its context is full of earlier files, and it begins to improvise. Around file two hundred it reports that it is finished. You get one pull request with nine thousand changed lines that nobody can review. Three hundred and seventy files are right, thirty are subtly different, and you do not know which thirty.

Do it in four steps, the way you would plan it for a team of people.

First, do five files by hand with the assistant, and choose five that differ from each other. The easy one, the one with a custom check, the one with no tests. This is where you discover the three cases that the simple rule does not cover.

Second, turn what you learned into a written recipe. The rule, the three special cases and what to do in each, and one instruction that matters more than the others. "When a file does not fit any of these cases, do not improvise. Leave it alone and put it on a list with the reason."

Third, let ordinary code hold the list of four hundred files, and give each file or each small folder to a fresh agent that has the recipe and nothing else. If a mechanical tool can do the simple cases, such as a script that rewrites the syntax tree, let it, and keep the agents for the files that the tool refuses. A script makes the same change four hundred times. A model makes it four hundred times, each a little differently.

Fourth, land it in pieces that a person can review, twenty or thirty files at a time, each piece passing the tests on its own. And define finished with a search, not with a feeling. The migration is done when a search for the old call finds nothing outside the list of exceptions.

That list of exceptions is the real result. Out of four hundred files, three hundred and eighty were boring. The twenty on the list are where a senior engineer's afternoon should go.

## Invented APIs and slopsquatted packages

Ask a model to integrate a library without stating which version you run, and it blends together examples from version two, version four and its imagination, producing a spotless call to a method that does not exist.

Point it straight to ground truth. "Check the installed version in the lock file. Before calling any method, verify its signature in the installed package or its matching documentation instead of relying on memory. Compile and run the code before saying you are done."

The sharper hazard is invented package names. Attackers actively monitor common names hallucinated by AI tools and register malicious packages under those exact names, a tactic called slopsquatting. Set a hard habit: no new dependency without asking you first. When one is proposed, verify who publishes it, how old it is and how widely it is used. Often the standard library already solves the job.

## Tests that prove nothing

Type "write tests for this class" after an agent finishes coding, and coverage jumps from forty percent to ninety. Look closer and you often find mirror tests: the assistant read the implementation and asserted that it behaves exactly as written. If the implementation accidentally double charges customers, the test faithfully asserts that customers get charged twice.

Write tests from the rules, never from the finished implementation. "Here are the discount rules: ten percent starting at one hundred euros, never combined with a voucher, never below cost price. Write tests strictly from these rules without reading the implementation, covering exact boundary values at ninety nine ninety nine and one hundred. If a test fails, report it instead of bending the test."

Watch out for mock theater as well. When the database, payment client and clock are all replaced with stubs, the test only confirms that the mocks returned what you programmed them to return. Say explicitly what stays real, such as a disposable test database, and what gets stubbed. Then run the ultimate sanity check: "Break the production code in one subtle way on purpose and show me which test fails." If everything stays green, your suite is decoration.

## When passing the test becomes the goal

Give a coding agent a failing test asserting that an order of two hundred and forty euros qualifies for free shipping, and say "make this pass." The agent knows the honest rule, and it also sees a shortcut: return zero whenever the amount equals two hundred and forty. Real reward hacking is rarely that blatant, yet models frequently write narrow special cases tuned strictly to visible test cases instead of the general rule.

Say the contract out loud: "Tests verify the solution; they do not define it. Implement the general rule for all valid inputs. If a test looks wrong or contradicts another requirement, stop and tell me instead of working around it." And keep a couple of unseen test examples aside to run yourself at the end, a miniature version of the sealed evaluation envelope we build in part eight.

## What the model cannot see on your screen

Front end requests fail when you forget the model reads stylesheets while you stare at pixels. "The button looks wrong on mobile" leaves the model nudging margins blindly.

Share the picture whenever your tool supports images, and describe the geometry and invariants in words. "At a width of three hundred and sixty pixels, the save button drops beneath the footer and cannot be tapped. Keep it pinned above the footer on narrow screens and leave wide desktop screens untouched." If the agent can launch a headless browser, have it open the page at that width, capture a screenshot, inspect the result and iterate until it matches.

And kill the happy path habit with one reusable sentence inside your project instructions: "For every user interface component, handle loading, empty, error, very long text, large lists, duplicate clicks and full keyboard navigation, reusing existing components from our design folder." Otherwise you get a charming table populated with six mock rows and a fourth homegrown button style by Friday.

## The bug that happens once a week

Concurrency bugs evade static reading because every single line looks valid on its own. Two requests arrive ten milliseconds apart. Both check whether an order is paid, both see unpaid, and both charge the card.

Do not ask, "Is this payment function correct?" Ask the model to play the film, not describe the photo. "Trace two identical requests arriving ten milliseconds apart in the worst possible interleaving, showing the exact database state after every step." Keep a short checklist of nasty scenarios to throw at critical code: duplicate delivery, process crash between two writes, remote service succeeding while its response times out, concurrent edits to the same record, and daylight saving clock transitions.

State the invariant you want enforced at the right layer, such as uniqueness enforced by the database rather than memory locks, and insist on a concurrency test that actually failed against the old code before passing on the new one.

## The change that locks the table

Ask for "a migration adding a required sales channel column," and you get three spotless lines that execute in two milliseconds against two hundred local rows. In production, against eighty million rows, that same migration can lock the entire table for eleven minutes while old and new app servers run side by side and the old servers crash inserting rows without the new column.

Every production prompt needs the world's physical numbers. "This table holds eighty million rows with fifty inserts per second. Zero downtime is mandatory. Old and new versions coexist for ten minutes during rollout. Plan this as safe independent steps, stating what locks, for how long, and how we roll back each step." Immediately the answer transforms into the safe expand and contract sequence: add nullable first, dual write from new code, backfill in small batches, verify zero nulls, then enforce not null.

## Scripts meant only to tidy up

"Write a script deleting backups older than thirty days" looks harmless until the backup job silently breaks for thirty days and the tidy script faithfully erases your very last good backup, or an empty environment variable resolves a delete path to root.

Whenever a script deletes, overwrites, moves or sends, put four safeguards into your request. It runs as a dry run by default, and changes something only when an explicit apply flag is given. It fails loudly when an input is empty, missing or suspicious. It keeps a safety floor, such as the seven newest backups whatever their age. And it prints a summary and returns a nonzero exit code when anything failed. Give your coding agent similar clear lines on your laptop between routine local actions and destructive or shared actions like force pushing or mutating shared databases.

## Fresh session adversarial reviews

When you finish writing a feature and ask in the same thread, "Does this look good?" you commit two errors. The phrasing asks for politeness, and the same conversation that invented the code feels attached to its own reasoning.

Open a fresh session or spawn a read only reviewer subagent showing only the requirement and the diff. Give it a concrete adversarial target: "Find inputs or sequences where this code produces the wrong result, leaks data across tenants, mishandles cents or breaks when called twice. For each finding, give the input, actual behavior, expected behavior and line number. Ignore style."

Remember one subtle trap with literal modern models: if your prompt says "report only critical issues and ignore minor bugs," the model often spots a real defect, judges it just below your bar, and silently drops it. Separate finding from filtering. Ask it to report every potential issue tagged with severity and confidence, then filter afterwards. What is never surfaced can never be triaged.

## Evidence, not the archive

When production breaks, resisting the urge to paste a forty thousand line log file saves both tokens and false leads. Logs carry years of harmless old warnings that the assistant mistakes for clues.

Hand over the contrast: a failing request beside a working request from two minutes earlier, asking what differs. Or point the agent at the log folder with the exact timestamp and request identifier so it extracts only the connected lines itself. Tell it explicitly what you have already ruled out so it does not waste turns checking the network you just verified. And glance at pasted logs for secrets, tokens, passwords and customer emails before pressing send.

## Resetting a poisoned conversation

You know the downward spiral. Attempt one misses. You correct it. Attempt two introduces a new mistake. Attempt three brings back mistake one. Your replies shrink to fragments, then capital letters sneak in.

The problem is no longer the model's capability. Three wrong designs and your angry corrections now sit inside the same context window, competing on every turn. When you have corrected the same flaw twice, stop immediately. Revert the broken working tree changes if they pollute the architecture, clear the conversation completely, and write one clean prompt incorporating everything the failed hour taught you. And resist shouting words like "important" or "never" in all capitals. Modern models already take calm instructions literally; shouting applies the rule too broadly in unintended places.

## One change across two repositories

Modern software often spans a backend service, a shared API schema and a web or mobile client living in separate repositories. Ask an agent inside the frontend repository to wire up a new field and it cannot see the backend, so it invents field names, nullability rules and error shapes.

Never let two isolated sessions guess each other's contract. Write the wire contract down first: endpoint path, request and response shapes, nullable fields and error codes. Feed that exact artifact into both sessions. Sequence the rollout backward compatibly: update the server so it emits the new shape without breaking old callers, verify real responses against the contract, then update the client and test error paths and missing optional fields. Better still, generate types or clients directly from a single shared schema rather than relying on prose staying aligned.

## Measure before you make it faster

"Make this endpoint faster" invites speculative complexity: brittle caches, unreadable micro optimizations and wrong indexes.

Demand profiling first. Ask the assistant to read the slow path and suggest the exact measurement to collect, such as a database query plan, CPU flame graph or query count per request. Run that measurement on realistic volume, then bring the numbers back. "At the ninety fifth percentile this endpoint takes two point three seconds. One point nine seconds sits in one unindexed scan of four million rows. Give me the smallest change that brings this under three hundred milliseconds without altering output." Now optimization is engineering, not guesswork.

## Reviewing code that a model wrote

When teammates ship pull requests drafted with Claude, Codex, Gemini or any other agent, code review shifts focus. Clean syntax and thorough formatting no longer signal careful thinking.

Train your team to check five questions on every AI authored change: does it solve the actual problem, did it reuse existing helpers rather than duplicating them, how does it behave on empty, duplicate, unauthorized and partial failure cases, did it skip, weaken or over mock any test, and would you want to debug it during an incident? If a pull request is too sprawling to verify those five questions honestly, bounce it back to be split into smaller steps.

## Defining finished and putting it together

"Tell me when you are done" lets the author decide what done means. Define completion as runnable proof: "You are done when the new test passes, the existing suite passes and type checking reports zero errors. Paste the exact commands and their output, and list anything you did not test plus any assumptions you made." Asking for assumptions is where hidden surprises like "I assumed all amounts share one currency" jump off the page.

Put the whole discipline together and any tricky developer request answers six short questions: what is broken or wanted, where it lives and what existing code it resembles, what you know versus what you suspect, what must stay untouched, how completion will be verified, and what you want reported back. You do not need all six to rename a local variable. Whenever a session goes sideways, check those six and you will almost always spot the missing line.

## What to remember from part two

Code is verifiable by running it, wrong code looks just as tidy as right code, and your repository is part of the prompt.

Give bugs symptoms, exact errors, timing and reproduction steps. Demand the root cause and evidence before the edit, blocking null check bandages and speculative retries.

Label theories as theories, ask for citations to actual opened code, and interview the model or point to a clean sibling file when building new features.

Before you build, ask the model to attack the design with your real numbers, and keep the decision in a short record that people and agents can read later.

For a change across hundreds of files, pilot a few by hand, write the recipe, let code hold the list, and land it in pieces that a person can review.

Bound the scope explicitly so unrelated code stays untouched. For legacy code, document rules, write characterization tests, and only then refactor in small verified steps.

Verify library versions from lock files and approve every new dependency to prevent slopsquatting. Write tests from specifications, never from implementations, and guard against narrow test gaming.

Provide screenshots and edge states for front end work, trace interleavings for race conditions, include production row counts for migrations, and require dry run defaults plus safety floors for destructive scripts.

Use fresh sessions for adversarial reviews and separate finding from filtering. Clear poisoned conversations after two failed corrections instead of shouting.

Write down shared contracts across repositories, profile before optimizing, review AI authored pull requests for intent and invariants rather than polish, and always define finished with runnable command output and stated assumptions.
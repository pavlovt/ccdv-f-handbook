# Part Eight. Evaluation, Observability, and Debugging

Suppose you run a restaurant and want to know whether your soup is good.

In a bolt factory, testing is exact: measure length, pass or fail, identical every single run. Soup varies slightly every day. Too strict an exact match check rejects great bowls; throwing up your hands and saying taste cannot be measured leaves you discovering bad soup only when tables stay empty. Good kitchens taste systematically, checking heat, seasoning and balance across many bowls over time.

Every part of this book came back to one verb: measure. This part shows how to build practical evaluations, production visibility and repeatable debugging across any model or agent.

## Why unit tests break and what stays deterministic

Classic unit tests expect one exact output per input. Against a language model that legitimately phrases summaries differently across runs, exact string tests either flake constantly or pass weak results silently.

Replace exact matching on model behavior with statistical evaluation: run many realistic examples, score each against clear criteria, and track rates over time. "Ninety one percent accurate this week, down from ninety four last week" communicates far more than a green checkmark.

Keep classic deterministic unit tests right where they belong: around the model. Prompt assembly, schema parsing, retries, permission gates, tool validation, truncation guards and fallback routing behave identically every run and deserve fast, deterministic unit tests executing in milliseconds.

## Define success bars before tuning

Most teams write a prompt, poke four pet examples, smile and ship. Write measurable goals across multiple dimensions before tuning a single word: content accuracy, consistency across paraphrases, schema validity, safety boundaries, tone, latency percentiles and unit cost per successful task. Optimizing only one metric quietly breaks the rest.

## Messy datasets and the sealed envelope

An evaluation dataset made only of polite, clean textbook inputs produces gorgeous numbers right up to launch day. Pull examples from real anonymized traffic, domain experts' gnarliest edge cases and every production failure that ever escaped. Generated synthetic cases help expand coverage, though always inspect them because generated inputs tend to look overly polite and homogeneous. Oversample rare critical groups such as cancellations or safety flags so one fluke case never skews percentages wildly.

When you measure a system that raises alarms, such as a bot that reviews pull requests, the cases where it should stay silent matter as much as the cases where it should speak. You will hear that example in full near the end of this part.

Always split your collection in two: a development set you inspect and iterate against daily, and a sealed holdout envelope opened rarely to measure honest generalization. If you inspect failures inside the holdout envelope and tune your prompt on them, it stops being a holdout and becomes training data.

## Five judge tiers and trustworthy model judges

Pick the simplest judge that genuinely measures what matters. First is exact match for fixed labels, dates and identifiers: instant, free and infallible. Second is programmatic checks for schema validity, length bounds, required tokens and passing code tests. Third is embedding similarity against reference answers, used carefully because "take with alcohol" and "do not take with alcohol" look nearly identical in meaning space. Fourth is a language model acting as judge for faithfulness, tone and nuanced rubrics. Fifth is human review for high stakes launches, subjective taste and calibrating model judges.

Model judges work remarkably well under six rules. Give the judge crisp criteria, a yes or no question or a short rubric, and never "is this good". Ask for a fixed, structured verdict that you can average. Ask for the reasoning before the verdict, so that the judge thinks first and does not justify afterwards. Prefer a judge from a different model family than the one that wrote the answer, so that it is not partial to its own phrasing. Calibrate it against fifty items that people have graded before you trust it. And watch for length bias, because model judges consistently flatter the longer and more elaborate answer.

## Evaluating coding agents on real repositories

Grading an autonomous coding agent takes more discipline than grading a summary, because one lucky run hides wild variance.

Build a compact internal benchmark of twenty or thirty historical bugs or small features from your own repository. Pin each task to its exact starting commit inside a clean reproducible container, supply only the issue text and snapshot without future fixes, and grade automatically using a hidden test suite the agent cannot see or edit.

Run each task multiple times and record both pass rate across single attempts and the odds that at least one of k attempts succeeds, commonly called pass at k. A big gap between one shot reliability and five shot luck signals fragility before users feel it. Separate infrastructure failures, like broken package mirrors or container timeouts, from genuine agent failures so you fix the right system.

## How big is a real difference?

A team lead is shown two numbers. The old prompt scores eighty six percent on the evaluation set, and the new one scores eighty nine. The developer wants to ship. Should you?

It depends on something that almost nobody measures, which is how much the score moves when nothing changes. Run the old prompt on the same set three times. If you get eighty five, eighty eight and eighty six, then three points is the weather, and the new prompt has shown nothing yet.

The size of the set matters just as much. With fifty cases, each case is two points. A jump from eighty six to ninety is two cases, and two cases can flip because of one ambiguous label. With fifty cases you can see a large effect and you cannot see a small one. To trust a difference of three points you need several hundred cases, or several runs of each case.

So agree on the rule before anybody looks at a result. Run the baseline twice and write down how far apart the runs are. Call a change an improvement only when it beats the baseline by clearly more than that. When it is close, do not argue about the total. Look at the cases that changed. Which ones went from wrong to right, and which from right to wrong? Ten fixed and none broken is a real gain, whatever the total says. Eight fixed and six broken is a different prompt and not a better one, and the six deserve a look before anything ships.

## Regression slices, pipeline tiers, and the two sisters of quality

Because everything flows through one shared context stream, editing one sentence or swapping one model version can quietly degrade unrelated tasks. Save a baseline, change one variable at a time, re run everything, and inspect individual category slices rather than only the headline average. A headline score climbing from eighty eight to ninety one percent can hide cancellation queries collapsing from ninety to eighty if cancellations make up only a small slice of traffic.

Tier your test suite inside continuous integration by speed and cost. On every code push, run deterministic zero cost unit tests over prompt builders, parsers and stored edge responses including truncated outputs, refusals and thinking blocks preceding text. Whenever prompts, tools or model settings change, run a focused thirty to fifty case core evaluation reporting diffs right inside the pull request, setting tolerance bands to absorb tiny natural noise while keeping zero tolerance blockers on hard safety rules such as zero tenant leaks. Overnight or pre release, run the complete multi trial suite inside the asynchronous batch lane at half price.

Always display quality beside its two sisters: cost per finished correct job and latency percentiles. Check both the median, where half of users finish, and the ninety fifth percentile, which exposes the slow tail writing angry support tickets. Pick the cheapest, fastest configuration clearing your quality bar.

## Observability and multi turn trajectories

In production you see only what you recorded ahead of time. So record the same facts for every call, as structured fields and not as free text. A trace identifier that connects every step of one run. A code for the user or tenant that does not reveal who they are. The prompt version, the model and the effort level. The token counts, with cached and thinking tokens separate. The latency and the stop reason. The names of the tools, the identifiers of the retrieved documents and any validation failure. And the signals from users, such as an edit or a thumbs down. Keep raw customer content and secrets out of the default logs.

For agents, capture each turn as a span in a trace, so that you can see the exact crossroads where a run went a different way. Save golden traces from runs that went well. Whenever a provider updates a model, or you change a tool description or a prompt, replay those tasks and compare the paths side by side. The second worked example at the end of this part shows what that catches.

## Six suspects when debugging, and two classic cases

When production misbehaves, resist patching the prompt first. Capture the exact failing request as sent, replay it several times to check whether the failure is deterministic or intermittent, and interrogate six suspects in order.

The first suspect is the context. Put the perfect, hand picked source paragraph into the request and run it again. If the answer is suddenly right, retrieval was the culprit.

The second is the wording of the prompt. Keep the same context, and simplify or clarify the instructions.

The third is the tools. Look at the raw inputs and outputs of each call, and call the tool by hand without any model.

The fourth is the model's capability. Send the identical, clean request to a stronger tier or at higher effort, and do that only after the first three suspects are cleared.

The fifth is the settings. Look at the stop reason and the output cap for a silent truncation.

The sixth is your own code. Check how messages are serialized, how history is cut, and how the blocks of the answer are parsed.

Two real cases show why discipline pays off. An online shop swore its model hallucinated coffee machine prices one time in five. Replaying one failing log failed ten out of ten times, proving determinism. Inside the retrieved context sat an expired November sale page triggered whenever customers typed "discount." Fixing index expiration ended the mystery without doubling model spend.

In a second case, a support bot forgot early facts in long chats. Everyone blamed context window decay. One engineer simply counted messages in the payload: twenty instead of twenty three. A year old history query capped database loads at twenty rows. Models rarely invent sharp round numbers like twenty; programmers do.

## Experiments in production and closing the loop

Offline evaluations prove a change looks healthy before launch; real users confirm it moves business reality. Split experiments by user rather than individual request so nobody switches assistants mid sentence. Declare your primary metric and safety guardrails like errors, latency and cost before starting. Ramp from a small percentage, tag every request with its exact variant, wait full weekly cycles so weekday and weekend habits balance out, and keep prompt version rollback as fast as flipping one configuration flag.

Turn every escaped production mistake into a permanent evaluation case so your team pays for each bug only once. Over a year, a well curated evaluation set becomes more valuable than any single prompt you write.

## Worked example: benchmarking a pull request review bot

Suppose your team changes the prompt or switches models on a code review bot and wants objective proof before enabling it across forty repositories.

Your version control history already holds the goldmine. Walk back through the past year of real production bugs. For each bug fix, locate the earlier pull request that quietly introduced the defect and slipped past human review. Forty of those commits form your positive set, each annotated with the exact file, line and defect explanation.

Now add the half teams forget: forty clean pull requests from the same period that ran in production for a full year with zero incidents, where the right behavior is staying quiet or offering minimal notes. Without clean controls, the benchmark crowns the chattiest bot that flags every single line.

Track two competing metrics side by side: bug recall on real defect commits, and false alarm count per clean pull request. Recall tells you whether the bot catches disasters. False alarms decide whether engineers trust or mute it within a fortnight. Finally, strip future git commits from the snapshot so the bot cannot cheat by reading the later bug fix, and keep a sealed subset reserved strictly for major model bake offs.

## Worked example: catching a silent drift at step seven

An autonomous support agent resolves billing disputes cleanly in six turns on Monday. On Wednesday, after a minor tool description tweak and a routine minor model update, customers begin seeing slower replies and slightly higher refunds, yet single turn evals remain green and zero exceptions fire.

Diffing saved golden trajectories reveals the hidden drift inside two minutes. Before the change, the agent searched orders first, inspected payment status second and checked policy third. After the change, ambiguity inside the updated description nudged it to call a broad search twice, recover from an invalid argument error, skip checking a subtle exclusion rule and waste four extra turns carrying giant tool outputs.

Nothing crashed. No unit test blinked. Golden trace replay caught a step seven drift in five minutes that monthly invoicing would have hidden for five weeks.

## What to remember from part eight

Replace exact string checks on model outputs with statistical evaluations, while keeping classic unit tests for all deterministic wrapper code.

Set multi dimensional success bars up front. Build messy realistic datasets, include clean control cases for alarm systems, and guard a sealed holdout set.

Pick the simplest reliable judge. Cross family model judges need clear rubrics, structured verdicts, reasoning before verdict, human calibration and length bias checks.

Evaluate coding agents on pinned repository snapshots with hidden tests and repeated runs, separating environment flakes from model defects.

Measure how much a score moves when nothing changes, and call a change an improvement only when it clearly beats that. When totals are close, read the cases that flipped.

Slice regression metrics by category, tier evaluations across the build pipeline, and pair quality with cost per finished job plus ninety fifth percentile latency.

Log structured trace metadata and replay golden trajectories after model or tool upgrades. Debug systematically across context, prompt, tools, model, settings and your own code.

Run production experiments split by user with pre declared metrics, whole week cycles and fast rollback, turning every real failure into a permanent test case.
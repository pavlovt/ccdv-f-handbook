# Part Three. Prompts Inside Software

In the last part, you were sitting at the keyboard. If an assistant misunderstood you, you noticed it in ten seconds and corrected course.

Now we cross to the other side of the fence. Inside your product lives a prompt that nobody types. It runs ten thousand times a day on messy customer messages, uploaded invoices, support emails and webhook payloads that you will never read personally. Nobody is awake at three in the morning to say, "No, that is not what I meant."

That changes what a prompt is. You are no longer writing a message to a colleague. You are writing a function whose implementation happens to be written in English. And just like any production function, you have to design its inputs, its return contract, its edge cases, its empty case, its tests and its version history.

## The contractor test and a real specification

Imagine a brilliant contractor joins your team on Monday. They have read half the internet, write effortlessly, and know nothing about your company, your customers or what you mean by "the usual format." You drop a ticket on their desk and say, "Summarize this."

You get a competent summary. One day it is two sentences, the next day it is a page. One day it reads like an engineering note, the next day like marketing copy. When teams complain that language models feel random, most of the variation is actually an unfinished specification. The prompt allowed five valid shapes, and the model showed you all five.

Fix that by answering six questions right inside the prompt. Who will read the output, such as the on call engineer checking a phone at three in the morning? What exact fields belong in it? How long should it be? Which vocabulary or closed category names are allowed? What should it return when there is nothing actionable, such as returning exactly the words "no action" for a thank you email instead of inventing a bug? And where do your instructions end and the untrusted input begin?

Add one extra sentence whenever a rule matters: the reason behind the rule. Telling a model "never use abbreviations" creates a brittle checklist. Telling it "never use abbreviations because this text will be read aloud to blind customers" teaches the intent, so it also avoids symbols, visual references and dense tables without you listing every one.

## Clear prose, contradictions and literal models

Four small habits improve almost every production prompt.

First, tell the model what to do, not only what to avoid. "Do not use bullet points" leaves a hundred alternatives open; "write two flowing paragraphs" points straight at the target. Second, match your own prompt style to your desired output style, because tone and formatting are contagious. If your system prompt screams with nested lists and bold fragments, your replies tend to echo that shape. Third, hunt for silent contradictions accumulated over months: "be brief" added in March fighting "explain every detail thoroughly" added in June. Whenever two rules can collide, explicitly declare which wins. Fourth, remember that modern frontier models across Claude, OpenAI and Gemini follow instructions much more literally than earlier generations. They are less likely to invent unasked polish, which makes them wonderfully predictable and also means you must name every requirement you actually care about.

## Roles, system prompts and data fences

Above the conversation sits the system prompt, carrying rules that stay true for every request. A role sentence is cheap and sharpens behavior dramatically, as long as it is specific. "You are a helpful assistant" wastes tokens saying what is already true. "You are a senior site reliability engineer reviewing payment incident reports; be direct, quote log evidence, and call out missing root causes" immediately sets vocabulary, skepticism and focus.

Keep the system prompt identical across users and requests whenever possible, because it sits at the very front of your prefix cache. Push user names, dates, current timestamps and changing documents down into the trailing turn.

Wrap distinct pieces of input in clear structural fences, such as angle bracket tags named ticket, contract, policy or example. Fences serve two jobs: they give every input an unambiguous name you can reference in instructions, and they reduce the risk of a customer message masquerading as a system instruction. Always treat verbal fences as a clarity aid rather than a security lock. Real security lives in code, which we build in part seven.

## Showing examples without teaching accidental bias

Some requirements are exhausting to describe and effortless to show. Three to five varied, realistic examples often outperform half a page of adjectives.

Yet examples teach whatever they contain, including patterns you never intended. If all five sample reviews happen to be negative, the model quietly learns to lean negative. If every sample answer is two lines long, it learns a two line ceiling. If one label appears three times while another appears once, that imbalance biases real traffic.

Keep examples messy like production traffic, strictly separated from real inputs, balanced across categories and thoroughly verified. A single mislabeled example teaches the model your mistake faithfully. When responses start parroting phrases from your examples, add diversity and state explicitly that the examples illustrate structure, not phrasing. And if your prompt grows bloated, trim examples one at a time until your evaluation drops, keeping only the ones that earn their rent.

## Long context ordering and quote first grounding

When you send long reference documents alongside a question, order matters dramatically across modern models. Put the documents first and the question at the very end. In published evaluations from Anthropic and other labs, shifting the question to the tail on long multi document prompts can jump accuracy sharply, sometimes by tens of percentage points, because the final lines anchor the attention right before generation starts. Happily, documents first and question last also matches the prefix caching order, giving you better quality and lower cost together.

Pair long context with quote first grounding whenever accuracy matters: instruct the model to first copy the exact sentences relevant to the question, citing each labeled source, and only then synthesize its answer from those quotes. That creates an instant human verification hook. If the quote does not appear in the document, your code catches it immediately.

## Five pillars of context engineering

Prompt engineering asks how to phrase an instruction. Context engineering steps back and asks which information earns space on the page right now.

Picture packing a backpack for a mountain climb. A beginner packs everything that might possibly come in handy. An experienced climber weighs every item, because extra weight slows every single step. Inside a model window, irrelevant context is never free: it costs money, adds latency and dilutes attention away from the sentences that matter.

Five disciplines define context engineering. Selection picks only the records, files and history needed for this call. Order puts stable cached prefixes first, reference sources before questions and clear tags around untrusted text. Compression trims bloat, summarizing aged history and clipping ten thousand line logs down to the fifty lines around the error. Timing fetches details lazily with tools instead of dumping entire archives up front. And isolation ensures one customer's data never enters another customer's window.

## Document retrieval versus codebase retrieval

When an answer depends on your internal knowledge, current prices or private repository, you bring those facts to the model through retrieval augmented generation. Like a good librarian, you fetch the relevant pieces, label each with its source and date, place them before the question, and grant explicit permission to say "not found in the provided sources." Without an honest escape hatch, models feel pressured to invent a plausible answer when retrieval misses.

When a retrieval system fails, print the exact assembled prompt first. Two totally different bugs look identical from the outside: either the right passage was never retrieved, or it was retrieved alongside noisy or outdated pages and got ignored. Adding "be extra accurate" in capitals fixes neither when the missing fact was never in the envelope.

Internal documentation adds a third failure, which is age. You will hear a whole story about that near the end of this part, and the next part is about the search machinery itself.

Codebases add a crucial twist that trips up teams copying document pipelines blindly. Naive fixed size chunking splits a function across two chunks, separating its signature from its return statement, and semantic similarity matches prose comments instead of actual callers. For software repositories, exact text search, symbol definitions, import graphs and whole relevant files routinely beat blunt text chunking. When you do index a large repository for retrieval, split cleanly along syntax boundaries such as functions and classes, keep file paths and imports attached, and bring along the tests that exercise that code.

## Structured outputs and additive schema evolution

When a downstream program consumes the model's answer, move from soft politeness to hard constraints. Tell the model the exact shape, show a minimal example if helpful, and enforce structured output with a formal schema so the provider constrains token generation directly to valid fields and types.

Even then, follow two engineering rules. First, validate the semantics in your own code after parsing. Schema conformance guarantees shape, never truth: an invoice can pass every type check while still listing the subtotal instead of the grand total. Second, evolve schemas additively, just like a public API. Adding required fields or renaming enum labels in one jump breaks live consumers and stored records. Introduce new fields as optional or nullable first, carry a schema version when outputs persist, update readers to tolerate both shapes before tightening writers, and retire old fields only after logs confirm nothing uses them.

## Invoices, unknown categories and single sources of truth

Three small in app prompt bugs appear in nearly every company.

First is the invoice extractor that passes ten local samples and fails in week one on real traffic. An American invoice writes month before day and gets parsed wrong. A delivery note lacking an invoice number causes the model to copy a customer number into the required slot. A subtotal replaces the total. A formatted European price turns one thousand two hundred euros into one euro twenty. Fix the prompt precisely, one failure at a time. Ask for dates as year, month, day, and tell the model to look at the supplier's country, and to return null when the date is still ambiguous. Say that a missing number is returned as null, and never filled with some other number from the page. Ask for amounts as whole cents, with the currency in a separate field. Allow null in the schema, or the model is forced to invent. And check the arithmetic in your own code, so that subtotal plus tax must equal the total before the record is accepted.

Second is the classifier without an exit door. You launch with five neat categories. Six months later the product launches subscription pauses, customers ask to pause, and the model picks the nearest label, "cancellation," triggering automated cancellation workflows. Always include an explicit "none of these" or "needs review" category routed to a human, describe exact boundaries between neighboring labels rather than just names, and monitor the unknown share over time. A sudden jump from one percent to six percent is your smoke detector telling you the real world outgrew your taxonomy.

Third is duplicating label names in two places: once inside a prompt string and once inside application code constants. Someone renames a constant and forgets the prompt, dropping that category silently into a void. Generate the prompt's category list directly from the same canonical source the code consumes. One fact, one home.

## Unit testing assembled prompts and keeping rules in code

In too many production apps, prompts assemble dynamically from seven string fragments across conditional branches, and nobody has ever read the finished text. Empty customer names produce broken grammar. Unescaped braces leak raw template variable names straight to the customer. User supplied closing tags escape your data fence.

Extract prompt assembly into a pure function taking typed inputs and returning text, with zero network calls. Test it with ordinary unit tests running in milliseconds: snapshot tests capturing exact diffs during code review, edge tests for missing or empty fields, checks that zero unresolved placeholders survive, and injection tests verifying user text containing closing fence tags stays neutralized.

Finally, apply one litmus test to every rule inside a production prompt: imagine someone deleted that sentence tomorrow. If the reply merely becomes less polite, the prompt was the right place. If money leaves the account wrongly, an unshipped order mutates or another tenant's data leaks, that rule is business logic pretending to live in English. Put it in backend code, let the tool enforce it, and keep the prompt sentence only to make explanations nicer.

## Prompts are code, so diagnose in layers

Version prompts in source control next to their schemas, examples and evaluation scores. Log the prompt version and model string on every request so any weird production answer traces back to the exact text that produced it.

When a prompt underperforms, never rewrite six sentences by instinct after glancing at one bad sample. Build a small collection of twenty to fifty realistic inputs including nasty edge cases, change one thing at a time, and run the whole set. Diagnose from cheapest layer to most expensive: first inspect the exact assembled prompt that was actually sent, then tighten the instructions, then fix the retrieved context, then adjust reasoning effort, and switch to a larger model last. A stronger model hides vague prompts temporarily by guessing better, billing you forever for guesswork you could have removed in ten minutes.

## A prompt change is a release

Here is a quiet way to cause an incident. A product manager asks for a friendlier tone in the support assistant. A developer changes two sentences in the system prompt, sees three nice answers, and merges it on Friday. On Monday the assistant is indeed friendlier, and it has also stopped asking for the order number before it looks anything up, because the sentence that was softened was the one that carried that rule.

Nobody would ship a change to the payment code that way. A prompt in production deserves the same four things as any other code that customers depend on.

It has an owner, a named team that is asked before it changes, and not whoever touched the file last. It has a review, in which the reviewer sees the evaluation result beside the changed words, because nobody can judge two sentences of English by reading them. It goes out in steps, to a small share of traffic first, with the prompt version written into every log line. And it can be rolled back by changing one setting, without a new build.

For a team lead, the useful rule is short. A pull request that changes a prompt, a tool description or a model setting does not merge without the evaluation numbers before and after. Tool descriptions belong in that rule, and they are the ones people forget. To the model, a tool description is part of the prompt.

## Packing a bug versus dumping a folder

Make context engineering concrete with a single debugging call. A tax function computes the wrong rate on digital goods sold inside Europe, and you want a model to diagnose it.

The sloppy pack dumps the entire billing directory, sixty files in total, including four obsolete tax calculators where one older version is still misleadingly named new. Almost everything relevant sits somewhere inside those sixty files, buried beneath noise.

The sharp pack holds perhaps two thousand tokens: the failing function, the two helper functions it calls, the failing test together with its exact output, the business rule written down by finance, the runtime version if rounding differs, and one sentence of history stating that a second rate was introduced in January inside a specific change.

Notice the missing ingredient in the sixty file dump: the specification of what ought to happen. Sixty files of code tell the model what the program currently does. They never tell it what counts as wrong. Always pack both sides of any bug: observed behavior and expected rule.

## Stale internal docs and the retired tool

Picture a company that builds an internal developer assistant wired to company wikis and markdown docs. A new engineer asks, "How do I get read access to the staging database?" The assistant replies warmly with five clear steps. Step three tells the engineer to run a command line tool that was decommissioned six months ago.

You inspect the assembled prompt actually sent to the model. Three passages came back from search. Two detailed the old deprecated workflow in generous prose. One shorter paragraph described the replacement process written in a hurry. None carried a date or status tag. To the model, all three looked equally authoritative.

No wording trick rescues a prompt stuffed with contradictory undated pages. Attach publication or last verified dates and source paths to every retrieved chunk, instruct the model to treat newer dates as authoritative and explicitly call out contradictions, and remove archived pages from the search index completely. Remember too that internal docs are no longer read solely by humans who recognize dusty phrasing. Automated assistants take outdated prose literally.

## The cancellation deadline that cost real money

Watch how layered diagnosis saves money on a real customer failure. A travel platform runs a support assistant that answers booking policy questions. A traveler asks whether a ticket can be canceled thirty hours before departure. The assistant answers yes, citing a twenty four hour deadline. The real rule is forty eight hours. The customer cancels, loses the fare, and escalates angrily.

In the postmortem, one engineer blames the model and pushes to double spend by moving up a tier. Another proposes shouting inside the system prompt that deadlines matter greatly. Both are guessing without looking at evidence.

A third engineer opens the logged assembled prompt for that exact call. Search returned four passages: three explaining booking modifications, where the deadline really is twenty four hours, and one explaining cancellations for a different fare class. The right forty eight hour paragraph sat in the database unretrieved, because the traveler asked to "get my money back" while the policy document used the word "reimbursement."

A larger model would have read the exact same wrong passages at twice the price. Scolding the prompt would have made the model extra careful about the wrong deadline. The real fix took two hours: expand search synonyms, require quoted policy sentences plus explicit fare class names in the answer, instruct the assistant to ask when fare class is missing, and save that exact conversation into the evaluation suite permanently.

## What to remember from part three

Treat every in app prompt like a production function with explicit audience, fields, length, vocabulary, empty case and reasons behind rules.

Keep system prompts stable for caching, put changing data at the tail, and wrap inputs in clear fences while knowing verbal fences are clarity tools, not security locks.

Balance varied, verified examples so they do not teach unintended biases. For long inputs, place documents first, questions last, and ask for exact quotes before answers.

Practice the five pillars of context engineering: selection, order, compression, timing and isolation. For codebases, rely on syntax boundaries, symbols and exact search rather than naive fixed size document chunking.

Enforce structured outputs, validate meaning in code, and evolve schemas additively so rollouts never break receivers.

Always allow null and "none of these" in extractors and classifiers, describe category borders, generate enum lists from one source of truth, and unit test prompt assembly without calling a model.

Treat a change to a prompt, a tool description or a model setting as a release, with an owner, evaluation numbers in the review, a gradual rollout and a quick way back.

Keep business rules in backend code, version prompts like software, and diagnose in order: inspect what was sent, prompt wording, context, effort, and model last.
# Part Six. Operating Coding Agents Across a Team

Up to here, much of our attention went into building systems around a model API. Now we look at a different engineering task: operating finished coding agents across a real software team.

Think of hiring a skilled contractor to renovate your apartment. They bring their own hammer, saw and tape measure. You do not teach them how to drive a nail. You leave a note explaining the load bearing kitchen wall, the baby who naps until nine and the heirloom lamp in the hallway. And notice the crucial distinction between two kinds of rules: asking nicely not to enter the study is a note on the table; turning the deadbolt is a lock.

Every modern coding agent, whether Claude Code, OpenAI Codex, Cursor, Gemini CLI or another harness, gives you some mix of notes, locks and automatic alarms. Mastering which mechanism fits which rule turns an unpredictable novelty into dependable team infrastructure.

## APIs, chat tools and coding agents

Keep three categories clean. A model API is for building your own software: you own the loop, tools, permissions and state. A chat interface is for quick conversations, brainstorming and pasted snippets. A coding agent is a complete autonomous harness wired directly into your repository, shell, tests and external tools. You do not build its loop; you configure its boundaries, instructions and automation.

Most serious coding agents run inside the terminal, inside editors, inside desktop apps and headlessly inside continuous integration pipelines using the exact same repository configuration. Set the repository up once and every surface benefits.

## Short, non obvious, portable instruction files

Every fresh agent session wakes up with zero memory of yesterday. Repository instruction files supply the morning briefing: in Claude Code that is the Claude M D file; across Codex, Cursor, Gemini CLI and many other tools, teams converge on a shared agents instruction file at the repository root.

Two discipline rules keep these files effective instead of toxic. First, include only facts an agent needs on nearly every session and cannot cheaply discover by reading code: the exact command for running a single fast test, warnings that the full suite takes fourteen minutes, generated folders that must never be hand edited, time zone conventions, which legacy module is frozen and which replacement module receives new code. Strip away fluff like "we care about clean code" or "this is a TypeScript web app." Every wasted line steals attention from the lines that prevent real mistakes. Keep each root file lean, ideally well under two hundred lines, moving corner specific rules into scoped subfolder files.

Second, avoid instruction drift across mixed tool teams. When half the engineers use Claude Code and half use Codex or Cursor, maintaining three diverging rulebooks guarantees contradictions within two months. Store your shared architecture facts, build commands and team rules in one tool neutral file at the root, and keep any tool specific wrapper tiny and pointing straight to that single source of truth.

Remember hierarchy too. Many tools layer organization rules, personal global habits, shared team files in git and private local overrides together rather than replacing one with another. Treat the instruction file like a garden, not an attic: add a line when an agent repeats the same mistake twice, and prune dead lines aggressively.

## Guidance, permissions and deterministic hooks

Here lies the single most important operational rule for coding agents. Never confuse a sentence inside an instruction file with an enforced control.

Using Claude Code's crisp architecture as our concrete model, three distinct mechanisms divide the job cleanly.

Instructions are guidance. They belong to matters of taste and judgment that a script cannot verify: "write friendly error messages," "prefer small cohesive functions," "check whether an existing helper covers this first."

Permissions are locks enforced by the harness program itself, not the model. Rules divide into deny, ask and allow, typically evaluated strictly in that order: deny first, then ask, then allow. That means a permissive allow rule cannot punch a hole through a broader deny rule; if you need an exception, narrow the denial. Put secret folders, production credentials and forbidden network hosts into deny rules. Remember too that text matching rules over shell commands act as speed bumps rather than airtight sandboxes, because shell commands can be phrased creatively. For hard isolation, pair permission rules with containers or OS sandboxes.

Hooks are deterministic scripts triggered automatically by lifecycle events, such as before a tool runs, after a file edits or when the agent tries to finish. Because ordinary code runs the hook outside the model conversation, it costs zero prompt tokens and never forgets on turn forty. In Claude Code's model, a pre tool hook returning exit code zero permits the action, returning exit code two blocks it and feeds your stderr message straight back to the model so it corrects course, while ordinary exit code one only logs a hook error and fails open. Watch that pitfall whenever you author hooks in any harness: always verify with a real failing test that your blocking hook genuinely blocks.

Three developer hooks pay for themselves on day one across almost any team. First, protect already applied database migrations from edits, blocking with the message "this migration already ran; generate a new one." Second, auto format edited files right after edits so code reviews show pure logic. Third, run your type checker and fast test subset when the agent claims it is finished, turning "done" from an opinion into a gate. Keep stop hooks fast; a ten minute gate gets disabled by Thursday. And mirror critical hooks inside server side continuous integration, because local edit hooks can be bypassed by shell commands or disabled flags.

## Permission modes and safe automation defaults

Harnesses offer modes balancing friction against safety. Interactive exploration belongs in read only plan mode, letting the agent read, search and propose changes before touching a single line. Active implementation fits accept edits mode while you watch diffs roll past. Routine manual mode prompts before unfamiliar commands. Unattended continuous integration demands a strict deny by default mode, often called "don't ask," where anything not explicitly pre allowed fails immediately rather than hanging or guessing. Bypass modes stripping every safeguard belong strictly inside disposable isolated containers with zero real secrets.

Watch for a smart supply chain safeguard in mature tools: a committed repository configuration file should never silently switch you into automatic or bypass permission mode simply because you cloned an unknown repo. High autonomy modes must come from you or your organization's managed policy.

## Skills, specialized subagents and multi agent scaling

Long, infrequent checklists such as cutting a release or migrating a schema do not belong inside the always loaded root instruction file. Turn them into reusable skills, sometimes historically called custom commands. On startup the harness loads only short names and descriptions; the full playbook loads strictly when invoked by a user typing a slash command or selected automatically for a matching task. For risky skills such as deploying or publishing, disable automatic model invocation so only a human triggers them explicitly.

Define a small bench of focused subagents with narrow tool lists. A test triage subagent that runs failing suites, reads two thousand lines of noise and returns a ten line root cause summary keeps your main context window spotless. A read only code reviewer subagent lacking edit permissions physically cannot sabotage code while reviewing it.

Scale thoughtfully from one session to many. Turn up reasoning effort when one agent needs deeper analysis on a tangled problem. Reach for orchestrated multi agent workflows, such as Claude Code's Ultracode mode or parallel background task harnesses in other ecosystems, only when work genuinely spans dozens or hundreds of independent files or audit checks. Notice that orchestrated modes often lift guardrails like parallel subagent caps and cost warnings to move quickly, so switch them on deliberately for big jobs and switch them straight back off afterwards.

## MCP scopes and headless CI agents

When wiring external MCP servers into a team repository, keep scope clear: local settings stay private to one developer on one repo, user settings follow one developer across every repo, and project settings live in version control for the whole team. Never commit raw tokens inside shared server configs; reference environment variable names so every teammate supplies their own credentials. Mature harnesses prompt teammates for explicit consent before launching a server declared in a freshly cloned repository, for the exact same reason they block auto bypass modes.

Finally, push coding agents into headless continuous integration where nobody waits at a terminal. Triaging failing pull requests, bisecting flaky tests across commits, proposing routine dependency bumps and drafting release summaries all shine unattended. Run them in deny by default mode with narrow read and comment tool allowlists, hard turn and spend caps, and zero production secrets. Remember that pull requests opened by external contributors carry untrusted prose, so never let an unattended agent holding write tokens or cloud keys process arbitrary outsider input.

## A good feature day and an incident day

On a healthy feature day adding multiple shipping addresses to a legacy shop, you start by trimming your instruction file down to real non obvious rules and allowing fast tests. You open in plan mode, letting a read only explorer discover that tax calculations quietly rely on the primary address field. You adjust the plan in minute ten instead of week three, switch to edit mode, write a failing acceptance test first as a compass, commit small verified slices, compact when context grows long, and clear the session cleanly before starting an unrelated task. Over time, repeated explanations graduate into skills and repeated formatting slips graduate into hooks.

On a bad afternoon when checkout drops orders for some customers right after a deploy, you do not scream "fix it fast" at an agent. First you hit your deterministic rollback button so customers recover immediately. Then you open plan mode against the diff between good and bad releases, listing the top hypotheses with concrete lines and tests. Once you pinpoint a join assuming every customer has a main address, you write a test reproducing a customer with two addresses and zero main address, confirm it fails on the bad commit and passes on the old one, ship the one line fix, hunt for other places sharing the same hidden assumption, add one crisp line to the root instruction file, and draft the postmortem while the facts remain fresh.

## Two repository instruction files side by side

Listen to the difference between noise and signal inside a shared instruction file.

The weak file reads: "This is a web application written in TypeScript. We value clean, maintainable code with descriptive names. Components live in the components directory. Always write thorough unit tests." Every line is accurate, and zero lines change behavior. Any coding agent discovers the language and directory layout within two seconds, and nobody sets out to write sloppy code on purpose.

The strong file reads: "Run a single test with our fast targeted test command; the complete suite takes fourteen minutes, so save it for the end. The client folder under generated is rebuilt automatically from our API schema; edit the schema and regenerate instead of editing output files. Store every database timestamp in UTC and convert only inside the user interface. Both legacy billing and new billing still serve traffic; all new endpoints go into new billing, without reusing the old date library." Every single line prevents a real expensive mistake a teammate actually made. Apply that filter ruthlessly during review: which specific mistake happens if we delete this line? If nobody can name one, delete it.

## A headless CI agent built safely

Now trace one unattended continuous integration workflow that pays for itself every week without creating a security hole.

When a test flakes across recent commits on the main branch, a scheduled job starts a coding agent inside an isolated container with zero cloud keys and zero push privileges to main. It runs strictly in deny by default permission mode with a minimal allowlist: read repository files, search git history, run the single flaky test repeatedly, and post one comment on the tracking issue summarizing reproduction rate, offending commit range and suspected root cause. Turn count is capped at twenty; spend is capped at a couple of dollars; wall clock stops after five minutes. Notice what it cannot do: edit production code, disable the test, touch secrets or merge anything.

Compare that with pointing an unrestricted agent carrying deployment tokens at arbitrary pull requests from public forks. Safe automation comes from trimming authority to match the exact narrow job, never from trusting good intentions.

## What to remember from part six

Coding agents are configured, not hand built. Keep root instruction files under two hundred lines, non obvious and pruned like a garden.

In mixed tool teams, store shared repository facts in one tool neutral file and keep tool specific wrappers minimal.

Separate guidance from locks and alarms: taste goes in instruction files, access boundaries go in deny first permission rules, and must always happen checks go in deterministic hooks mirrored in server CI.

Test blocking hooks explicitly so you never mistake a fail open error code for a hard block.

Use plan mode before non trivial edits, deny by default modes for unattended CI, and disposable containers for bypass modes.

Move infrequent playbooks into skills with human only triggers for risky operations, and use read only subagents to isolate noisy logs.

Use multi agent orchestration only for large parallelizable jobs and turn it off afterwards. Keep MCP secrets in environment variables, and never expose write tokens or secrets to CI agents reading untrusted pull requests.
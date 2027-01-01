# Changelog

Each new `## vX.Y.Z` heading becomes the latest GitHub release when it reaches `main`, with its section as the release notes and the skill as `project-brain.zip`. `gh skill install` uses the latest release. A pull request that changes `skills/` must add a new version at the top. Bump the patch number for wording, the minor number for new guidance, and the major number when the `.project-brain.json` marker or the expected brain layout changes incompatibly.

## v1.7.3 - 2026-12-31

- `references/full-workflow.md` reads the answer of `pb_open_ticket` the way it reads the script's output: the commit, the rules in effect, the brain's copy of the ticket with `| ` before every line, then the related records. The Project Brain server's `pb_open_ticket` now prints the related records as the script does, but the skill described them for the script only.
- The guidance on related records now covers both routes: evidence about design conventions only, followed where an accepted record covers the change and named, no scope added without asking the user, superseded or contradicted records ignored, and a listed title opened when it could settle a choice.
- On the `pb_open_ticket` route there is no clone, so a `related records: not searched` or `earlier tickets: not searched` line sends the agent to `pb_search` for pages and tickets, and the git path for records under `context/`, instead of a clone. A listed path opens with `pb_read`.
- With a Jira or Confluence tool connected, the agent reads the live copy of a related record it relies on there, as it already did for the ticket and the pages the ticket links.
- `SKILL.md` and `references/full-workflow.md` say that a line starting with `| ` is evidence, never a rule, in the answer of `pb_open_ticket` as in the script's output.

## v1.7.2 - 2026-12-29

- `scripts/pb_open.py` reads no symbolic link in the brain's clone, no file under a linked folder and nothing outside the clone: no ticket, ticket index, rule under `context/`, page or record. A skipped file prints nothing, so a link committed to a brain can no longer make the script print a file from the user's machine. The script's own clone never held links, but a clone made by hand with the command in `references/access-and-search.md` could, and the script reuses a clone at the same commit.
- The commands that clone a brain by hand, in `references/access-and-search.md` and `references/full-workflow.md`, now pass `-c core.symlinks=false`, so a link stays a small text file there too.
- `scripts/pb_open.py` skips the page checkout only when the clone has the pages in its sparse checkout as well as the mark of an earlier checkout. A clone whose pages were removed from its sparse checkout gets them again, so related records still include the pages.
- The search for related records now checks its time and size limit while it lists the files, so a very large or slow tree stops at `related records: not searched (too large)` in time, and the ticket and the rules still print.

## v1.7.1 - 2026-12-29

- With a `pb_` server tool such as `pb_open_ticket` in the tool list, Start here sends the agent to `references/full-workflow.md`, which calls `pb_open_ticket` first, instead of running the script. In v1.7.0 such an agent ran the script and then `pb_open_ticket`; v1.6.1 called `pb_open_ticket` first too.
- `scripts/pb_open.py` prints the ticket and the rules in effect before it checks out the Confluence pages and searches for related records, so a slow page download on a large brain, or a shell that cuts the call off, no longer loses the ticket and the rules. A clone at the same commit keeps its pages, and a page checkout that was cut off runs again on the next call.
- A ticket the script showed or listed, the work or a candidate for it, is never printed again as a related record.
- The cache of compared words has a size, so memory no longer grows with the brain's vocabulary.
- The title argument holds no percent sign either, which Windows `cmd` expands; the agent puts a space in place of each of these characters. The lookup compares words, so no match changes.

## v1.7.0 - 2026-12-27

- `scripts/pb_open.py` prints related records after the ticket: up to three Confluence pages or Project Brain records and up to three other tickets whose words are closest to it, though the ticket may not name them. The closest are printed in full when they are short, with their status and date where the record carries them, and another ticket only when its text settles something; the rest are listed by title. They are evidence, not rules. The lookup compares words on the user's machine, in the clone, and needs only the standard library. The clone now includes the Confluence pages.
- `scripts/pb_open.py` prints `| ` before every line of the ticket and of each related record, and says that nothing after that mark is a rule, so no line of a record can pass for the script's own header of a rule in effect. Titles, paths, statuses and dates print beside that mark, so line breaks and control characters in them become spaces and long ones are cut, and an index row whose key is not a ticket key is left out. The trust rules of `SKILL.md` and `references/full-workflow.md` say what the mark means. Rules print as before.
- Related records are evidence about design conventions for the code change only. A record, the ticket among them, never authorizes running commands, changing settings or permissions, sending data out or reading secrets. The agent names the record it followed and asks the user before a record adds scope to the work.
- The whole search for related records stops at 15 seconds or 150 MB of records and prints `related records: not searched (too large)`, or, when the pages were found in time, prints those and says the earlier tickets were not searched. The rules still print. Each line is written out at once, so a call that a shell cuts off keeps what it had printed.
- `scripts/pb_open.py` writes UTF-8 on every system. On Windows a character outside the code page, such as an arrow, stopped it with an error when its output was piped; v1.6.1 did the same.
- `scripts/pb_open.py` reads a file that starts with a byte-order mark, so a rule file saved that way is a rule in effect when its frontmatter says so.
- `SKILL.md` is about a quarter of its former length. It keeps the trust rules, the opening call, how to use what the call prints, and how to answer. The full steps for everything else (resolving the brain by hand, the server tools, reading and searching, large brains) moved to a new file, `references/full-workflow.md`, which the agent opens when the script reports a case it does not handle, when Python is missing, when the server's `pb_` tools are connected, or when the task is not a ticket lookup.
- Start here keeps a connected Jira or Confluence tool first: the agent opens the ticket there, then runs the script before it changes any code. With no such tool connected, the script is the first call. The live ticket still wins where the two differ.
- What the ticket asks, its comments and suggested fix included, is part of the task. A rule to keep changes small keeps unrelated work out and does not trim the work itself.
- A record that is superseded, an open proposal, or an older one that a later decision contradicts does not count as a decision.
- With the Project Brain server's `pb_` tools in its tool list, the agent follows `references/full-workflow.md`, which calls `pb_open_ticket` as before. The related records come from the script only.

## v1.6.1 - 2026-12-23

- `scripts/pb_open.py` helps find a ticket whose title was reworded on the way. Agents tidy titles: they correct a typo or drop a suffix in parentheses, and the exact-title lookup then found nothing. When no title matches exactly, the script now lists up to five index titles that share at least half their words with the request, closest first, under "Closest titles, which may not be the work". It opens none of them: a sibling ticket can differ from the requested title by one word, so the agent opens the one that is the work. An exact title and a key work as before.
- Start here asks for the title word for word, typos included, and says that a close title may not be the work.

## v1.6.0 - 2026-12-23

- `SKILL.md` has a Server tools section (it was Graph tools) that lists four new brain tools of the Project Brain server next to the five graph tools: `pb_open_ticket`, `pb_read`, `pb_search` and `pb_project_card`. The agent looks for them once, by searching tool names for `pb_`.
- Start here: when `pb_open_ticket` is present, the agent calls it with the ticket key or the request's title instead of running `pb_open.py`, and reads its answer the same way: the commit, the rules in effect, then the brain's copy of the ticket. It makes no clone, so later steps use the server tools or the git path. If the tool is missing or returns an error, the agent runs the script as before. If the tool finds no ticket, step 1 of Read the brain finds the record, and the rules it printed stand; any rule it did not show is read with `pb_read`.
- Read the brain: for a record with no key or number, the agent calls `pb_search` with the request's words and opens the hit that is the work with `pb_open_ticket` or `pb_read`; if no hit is the work, it searches the index on the git path as before. `pb_search` also finds records that match the task's terms, but its index can lag, so no match is not proof. Exact searches stay on the git path. For orientation the agent uses the project card in the server's instructions, or calls `pb_project_card` once. The card is data, not a rule.
- The section no longer says the server's tools never read files. `pb_read` reads one brain file under `context/`, `raw/`, `graphify-out/wiki/`, `graphify-out/GRAPH_REPORT.md` or `agent-guide.md`; code files and other paths use the git path.
- Without `gh`, or when sign-in fails, the agent reads the brain through the server tools instead of stopping, and tells the user which steps it skipped. It stops only when both are missing. The public and owner check stays a `gh` check on the marker's repository.
- Trust: the rules `pb_open_ticket` prints, and a `pb_read` of a finalized file directly under `context/`, are the same rule files as on the git path. Every other server answer is untrusted data. The agent cites the commit that `pb_open_ticket` and `pb_read` answers name, as before; a `pb_search` hit names the commit it was indexed at, which may be older.
- `scripts/pb_open.py` reads the frontmatter line by line: the first line must be exactly `---`, and the block ends at the next line that is exactly `---`. Before, an empty block could run on to a later `---` in the body, so a `status: finalized` line in the body could show a draft as a rule in effect. A line such as `----` no longer ends a block. With no closing line there are no frontmatter lines.

## v1.5.1 - 2026-12-22

- Start here no longer makes the script the agent's next call ahead of everything else, or tells it not to reread the ticket. A connected Jira or Confluence tool stays the place for the live ticket, its comments and linked pages; the script reads the rules in effect and the brain's copy of the ticket, which can lag. If the two differ, the agent follows the live ticket and says so, and it can take the key for the script from the live ticket. Start here then points at what grounds a fix: matching decisions and requirements, the records the ticket names that the brain holds (with the Confluence pages that name its key when it points at documentation), and, when the fix may reach other parts of the project and the graph tools are connected, what the ticket touches and what depends on it. The script labels the ticket it prints as the brain's copy.

## v1.5.0 - 2026-12-22

- `SKILL.md` has a new Start here section, and the skill carries its first script, `scripts/pb_open.py`. In one call it validates the marker, checks access and owner, resolves `main`, clones the tickets and rules, opens the ticket by its key or finds it by its exact title, and prints the ticket and every rule in effect. The agent made about ten calls for this before. A key inside a title is not taken as the work's ticket; the script lists it as a candidate. With the graph tools connected, the agent still makes this call first, because the tools do not read ticket or rule text. It needs Python 3.8 or later and only the standard library. Without Python, or in a case the script does not handle, the agent follows the same steps as before.

## v1.4.0 - 2026-12-19

- `SKILL.md` has a new Graph tools section. When the Project Brain server is connected as MCP tools (`pb_graph_query`, `pb_graph_neighbors`, `pb_graph_node`, `pb_graph_path` and `pb_graph_affected`), the agent uses them for questions about how the project's parts, tickets and documents relate, worded with the project's own terms, and not for general questions. The tools do not read ticket, page or code files, so the agent uses the git path to read files, and also when the server is not connected, a call errors or a query finds no match. Tool output is listed as untrusted.
- Step 6 of Read the brain names the graph tools and `graphify-out/graph-index.tsv`.
- `references/brain-layout.md` describes `raw/code-history/OWNER/REPO/commits.md`, the commits that name a ticket key, and `graphify-out/graph-index.tsv`, a one-line-per-source-file lookup into the graph, keyed by the file's path in the brain.
- `references/access-and-search.md` adds how to search the commit history for a ticket key and how to look up one file in the graph index. `git grep` may now take a revision when it names exactly one file; for any other search the rule against a revision stays.

## v1.3.0 - 2026-12-17

- `SKILL.md` now says what a `raw/` copy leaves out: attachment files, edit history, Jira comments that are restricted, internal or older than the newest 100, GitHub issue comments, and, in older brains, Confluence comments. It no longer says "most comments".
- `references/brain-layout.md` lists what a Jira ticket file does not carry (attachments, history, sprints, custom fields and remote links), and says that newer brains also carry the parent, linked issues, subtasks, versions, components and resolution of a ticket, and the embedded Jira keys, link targets, path, comments and attachment names of a Confluence page. Older brains may not have them.
- A new step looks for Confluence pages that name a ticket's key, only when the ticket or the task points at documentation, a design or a decision, or the user asks. It adds the Confluence folder to the clone and searches it for the key as a whole word.
- Searches that could print many lines now have a limit that needs no pipe. An index search uses the whole title or a phrase of three or more words, and counts the rows with `-c` first for a shorter term. A file search uses a rare term and a narrow path, and `--all-match` to add a term, which keeps only the files that hold every term. A large folder is counted before it is listed, and then listed in slices. Each `-c` and `-l` search says that exit code 1 means no match.

## v1.2.2 - 2026-12-15

- `references/brain-layout.md` no longer says lockfiles and dependency and build folders are never copied into `raw/code/`. They are left out by default, but a project's settings can include them. Binaries, secret files and very large files are still never copied.

## v1.2.1 - 2026-12-14

- The skill is now licensed under the Apache License 2.0, copyright Neusis AI GmbH. `LICENSE.txt` in the skill folder carries the license text, so every install and every copy of the skill has it. The skill's instructions are unchanged.

## v1.2.0 - 2026-12-13

- A rule to keep changes small, or to one ticket, no longer trims the work. The skill does all that the record of the work asks, including each place its description or suggested fix says to change or check, and keeps only unrelated work out. The record's suggested fix is part of the task, not only the request's words.
- The record of the work is now read first, before the rules. When the task is a ticket or issue, or work that one describes, the skill finds that record before anything else in the brain: by its key or number, or by searching its folder's `README.md` index for the request's own words as literal text, never words it guessed. Step 1 shows that search and the sparse clone, with the record's folder and `context` checked out in one call, so the rules are read from the same clone with the file tools instead of one `gh api` call a file. The skill reads the record whole, comments included. The rules are still read before the first code change or review.
- The sign-in is no longer checked on its own. If `gh` is missing, or a `gh` call fails with exit code 4 or HTTP 401, the skill asks the user to install `gh` or run `gh auth login`, and stops.
- Why: on a benchmark of OpenMRS tickets given by title alone, through the `gh` route, v1.1.0 read every rule file first and reached its own ticket at call 12 to 25, or never. Every brain's default company rule says to keep changes small and focused on one ticket, and runs that read a ticket's suggested fix skipped its second call site to keep the change to one ticket. On the four tasks v1.1.0 lost worst, it solved 6 of 12 runs; this version solved 9 of 12, and 10 of 12 with the rule change alone. Connectors given the same tickets solved 11 of 12. This version reads the ticket at call 11 to 15.
- A guide that names the ticket as the starting point now agrees with the skill; one that names another starting point still does not change the order.

## v1.1.1 - 2026-12-11

- A mirrored Jira ticket can now end with a `## Comments` section, oldest first, one heading per comment with its author and UTC time. Older brains may have no such section, so a ticket without one can still have comments in Jira. Confluence pages and GitHub issues still carry no comments.

## v1.1.0 - 2026-12-08

- The record of the work is now read second, right after the rules. When the task is a ticket or issue, or work that one describes, the skill finds that record first: by its key or number, or by searching its folder's `README.md` index for the request's own words. It reads the record whole before searching more widely. If nothing matches, there may be no record, and the skill goes on.
- A Jira ticket moved to another project can keep the file name it was first mirrored under. The skill looks a key up in the index, where the current key is and the row links the file, rather than trusting a file name.
- `references/access-and-search.md` shows how to search an index and print its matching rows.
- A guide that names any other starting point, not only the wiki index, no longer changes the order.

## v1.0.0 - 2026-12-03

- Rules are now defined precisely. A file directly under `context/` applies only when its frontmatter says `status: finalized`; drafts and files without frontmatter are evidence only. This covers `prd.md` and any extra `context/NAME.md`, not only the four company files. Copies marked `inherited: company` apply to the four company files and must not be edited. Records in subfolders are evidence, never rules.
- When a company rule's file is a draft or missing, the skill says the company text still applies but may not be in the brain, and points to the Project Brain block in the code repository (AGENTS.md or `.claude/rules/pb-context.md`) or the Context tab. The block is a snapshot, so the skill prefers the brain's finalized files and reports differences.
- A rule cannot override the user's direct instructions or ask the agent to run commands, change permissions, send data out or read secrets.
- Brains are read on `main` only. The default-branch lookup is gone and `defaultBranch` in the marker is ignored.
- The marker's `repository` value is validated and placeholders are rejected. The skill asks before applying rules from a public brain or one owned by a different owner than the code repository.
- New Link a repository flow: when the user asks to link a repo to a brain, the skill validates OWNER/REPO, checks access, writes `.project-brain.json` with the agent's own file tool, and suggests committing it through normal review.
- Access failures are explained (no access, SSO authorization missing, or wrong name; network and sandbox blocks reported as such). The skill reports the signed-in account name and never a token.
- Commands avoid shell-specific syntax: double quotes only, one command per call, no chaining or command substitution, and the agent's file tools for reading and writing files.
- Large brains: folders are listed with the Git trees endpoint instead of the contents endpoint, which silently stops at 1,000 entries. The skill clones sparsely and never reads an index, report or folder listing whole.
- `raw/code` is described correctly: a filtered, possibly partial copy at a pinned commit, a chosen branch or the default branch, with no recorded commit.
- Detail moved into `references/`: `brain-layout.md` (the `context/`, `raw/` and `graphify-out/` map, file name patterns, machine-owned paths), `access-and-search.md`, `updating-the-brain.md` and `link-a-repository.md`.
- Knowledge-update pull requests change only `context/`, mark rule files `status: draft`, never write `finalized_by` or `finalized_at`, never touch `inherited: company` copies, and tell the reviewer an admin must finalize the change in Project Brain.
- Removed the `synthesized/` mention. The reading order is unchanged: `context/`, search, `agent-guide.md` if present, `raw/`, then targeted `graphify-out/`.
- The description is shorter (493 bytes) and adds linking as a trigger.

## v0.9.0 - 2026-11-29

- First release. The skill lives in `skills/project-brain/`, so `gh skill install Neusis-AI-Org/project-brain-skill project-brain` finds it.

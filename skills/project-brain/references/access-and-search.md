# Reading, errors, searching and large brains

Follow the command rules in SKILL.md (one command per call, double quotes only, no single quotes). SHA is the 40-character commit from SKILL.md step 6.

## Read and list

Read one known file (works up to 100 MB, unlike a listing). If a listing you already have shows it is over about 100 KB, read it from a clone in a line range with your file tool instead. Do not list a folder only to learn a size.

```
gh api "repos/OWNER/REPO/contents/PATH?ref=SHA" -H "Accept: application/vnd.github.raw+json"
```

List one folder, one level, as type, size and path. Use `SHA:context/product/decisions` and so on for other folders. Folders show a null size. Check sizes before opening a file.

```
gh api "repos/OWNER/REPO/git/trees/SHA:context" --jq ".tree[] | [.type, .size, .path]"
```

Never list a folder with the contents endpoint: it lists at most 1,000 entries and does not say it stopped.

A folder under `raw/` or `graphify-out/` can hold thousands of entries. Count them before you list it. FOLDER is its path in the brain, such as a folder of a code mirror under `raw/code/`:

```
gh api "repos/OWNER/REPO/git/trees/SHA:FOLDER" --jq ".tree | length"
```

Over about 100 entries, list a slice, and page on to the next 100 only if you need to:

```
gh api "repos/OWNER/REPO/git/trees/SHA:FOLDER" --jq ".tree[:100][] | [.type, .size, .path]"
```

A folder with subfolders: list it, then only the subfolder you need. A flat folder of records, such as `raw/jira/tickets`, needs no listing: open `KEY.md` directly, or search its `README.md` index.

## When a command fails

Decide by exit code and stderr, never by stdout.

- Not Found (HTTP 404), "Could not resolve to a Repository", or 403 on `gh repo view`: say "GitHub reports no access to OWNER/REPO. The account (NAME) may not be a member, the organization may require SSO authorization for this login, or the name in the marker may be wrong." Pass on any URL that follows "Authorize in your web browser". Stop. Do not guess other names or try other repositories.
- To name the account (never the token), run `gh auth status --json hosts --jq ".hosts[][] | select(.active) | .login"`. If your gh is too old for `--json`, take the name from the "Logged in to" line of `gh auth status` and show nothing else from it.
- `gh repo view` worked but the commit lookup fails with HTTP 422 ("No commit found") or 409 (empty repository): the repository has no `main` branch with commits, so it is not a usable Project Brain. Report that and stop.
- HTTP 401 or exit code 4: ask the user to run `gh auth login`.
- A connection, proxy, certificate or sandbox error with no HTTP status is a network or sandbox block, not missing access. Ask the user to allow api.github.com and github.com, or to approve running gh outside the sandbox. Do not retry with workarounds.
- A clone that fails on credentials after the API calls worked: ask the user to run `gh auth setup-git`.
- "destination path already exists and is not an empty directory": see the reuse rule below.

## Clone and search

Clone into `SCRATCH/pb-REPO-SHA7`. SCRATCH is the temporary folder your shell tool names, else the OS temp folder. REPO is the repository name, SHA7 the first 7 characters of the commit. Keep it outside the project. Do not create the folder first and do not delete it afterwards. If it already exists, reuse it only if `git -C "SCRATCH/pb-REPO-SHA7" remote get-url origin` names this brain repository; otherwise pick another folder name.

Sparse cone mode needs git 2.35 or newer (check `git --version`). On older git, do a plain shallow clone instead and drop `--filter=blob:none --sparse` and the sparse-checkout steps; a small brain is fine that way.

```
gh repo clone OWNER/REPO "SCRATCH/pb-REPO-SHA7" -- --depth 1 --branch main --filter=blob:none --sparse -c core.longpaths=true
```

Then check out the folders you need first: for the record of the work, its index folder, such as `raw/jira/tickets`, and `context` for the rules, in one call.

```
git -C "SCRATCH/pb-REPO-SHA7" sparse-checkout set --cone raw/jira/tickets context
```

`main` may have moved since the commit lookup, so cite what `git -C "SCRATCH/pb-REPO-SHA7" rev-parse HEAD` prints. The checkout holds only the folders you added, plus the root files. Add a folder when the task needs it, one at a time, for example:

```
git -C "SCRATCH/pb-REPO-SHA7" sparse-checkout add raw/jira/tickets
```

Leave `graphify-out` out unless the task is an architecture question. Adding any `graphify-out` folder also checks out the files directly in `graphify-out/`, including `graph.html` and `graph.json.gz`, so for a small question read `GRAPH_REPORT.md` alone with the single-file read command above. Search only the checked-out files. Do not give `git grep` a revision, because on a partial clone that fetches every file one by one.

```
git -C "SCRATCH/pb-REPO-SHA7" -c core.quotePath=false grep -l -i -F -e "TERM" -- . ":(exclude)graphify-out" ":(exclude).agents"
```

TERM is literal text. Repeat `-e "TERM"` for more terms. Read each match with your file tool. To find a Jira ticket, Confluence page or issue by title, search the README.md index in its folder instead of listing the folder.

`-l` prints file names only, or nothing with exit code 1 when nothing matches; exit code 1 is not an error here, it means no match. Search for a rare term (a key, an identifier, a class name or a whole phrase), not a common word, and limit the path to the folder you need, such as `-- context` or `-- raw/confluence`: in a folder of thousands of records a common word lists thousands of files, so search that folder's `README.md` index instead. If more than about 20 files match, narrow the path, or add a rarer term with `--all-match` so that only files holding every term are listed (repeated `-e` alone lists files holding any of them); do not read them all.

To find the record for a request without a key, search the index itself for the request's own words, without `-l`, so the matching rows print: each row has the title, the source id and a link to the file. Add the folder to the checkout first. Search for the whole title or a phrase of three or more words, which usually prints a row or two:

```
git -C "SCRATCH/pb-REPO-SHA7" grep -i -F -e "TERM" -- raw/jira/tickets/README.md
```

For a shorter term, count the matching rows first:

```
git -C "SCRATCH/pb-REPO-SHA7" grep -c -i -F -e "TERM" -- raw/jira/tickets/README.md
```

It prints `raw/jira/tickets/README.md:COUNT`, or nothing with exit code 1 when no row matches; exit code 1 is not an error here, it means no match. Print the rows only when about 20 or fewer match. Otherwise the words are too common: narrow with a rarer word, `--and -e "TERM2"`, and count again. A search for one key matches one row and needs no count.

## Pages about a ticket

Do this only when the ticket or the task points at documentation, a design or a decision, or the user asks. Add only `raw/confluence/spaces/SPACE` when you know the space, and the whole Confluence folder otherwise: on the blobless clone, adding a folder downloads every page in it. With no clone yet, clone first (above) and put that folder in the `sparse-checkout set` call. A brain with no Confluence folder adds nothing, and the search then finds nothing.

```
git -C "SCRATCH/pb-REPO-SHA7" sparse-checkout add raw/confluence
```

List the pages that name the key as a whole word, so that `PROJ-12` does not match `PROJ-123`:

```
git -C "SCRATCH/pb-REPO-SHA7" grep -l -w -F -e "KEY" -- raw/confluence
```

No output with exit code 1 means no page names the key; that is not an error. If more than about 20 pages match, narrow the path to `raw/confluence/spaces/SPACE`, or list only the pages that also hold a rarer term anywhere in them (`--and` would need both on one line):

```
git -C "SCRATCH/pb-REPO-SHA7" grep -l -w -F --all-match -e "KEY" -e "TERM" -- raw/confluence
```

Open only the pages whose title or space fits the ticket. In older brains a key appears in a page only where someone typed it in the text; newer brains also keep the keys of embedded Jira macros. Either way, no match is not proof that no page exists.

## Large folders without a clone

List with the tree endpoint, one folder at a time, counting first and listing a slice as in Read and list. For a small subtree, add `?recursive=1` to the URL, and list a slice the same way. A recursive call stops at 100,000 entries or 7 MB. Check it with `--jq ".truncated"`; when it is true, list subfolders one at a time or use the sparse clone. Do not open a file of hundreds of KB whole: search it, or read a line range with your file tool.

## Freshness

`raw/` is refreshed on a schedule the brain's admins set (from every 15 minutes to daily). The graph is built from an earlier commit and can miss newer records. If `agent-guide.md` exists, its "Sources and state" section gives the last sync and the last graph build. Otherwise deepen the clone and read the newest ingestion commit, whose subject starts with `sync(`:

```
git -C "SCRATCH/pb-REPO-SHA7" fetch --deepen 100
```

```
git -C "SCRATCH/pb-REPO-SHA7" log -1 --date=iso-strict --grep "^sync("
```

Read the Date line. If nothing is found, the last sync is older than that history. Say when a record may be stale.

## Unusual file names

Wiki pages are named after their titles and can contain spaces, brackets, quotes and non-ASCII letters. Raw code paths can contain brackets and dots. For such files, read the file from the clone with your file tool rather than through the contents endpoint. On Windows, very long paths or names that differ only in case may fail.


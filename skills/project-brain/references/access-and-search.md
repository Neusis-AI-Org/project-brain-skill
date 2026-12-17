# Reading, errors, searching and large brains

Follow the command rules in full-workflow.md (one command per call, double quotes only, no single quotes). SHA is the 40-character commit from full-workflow.md, Resolve the brain, step 6, or the commit the reader printed: if a lookup printed one, it is the only revision for this task.

## Read and list

Read one known file (works up to 100 MB, unlike a listing):

```
gh api "repos/OWNER/REPO/contents/PATH?ref=SHA" -H "Accept: application/vnd.github.raw+json"
```

List one folder, one level, as type, size and path. Use `SHA:context/product/decisions` and so on for other folders. Folders show a null size. Check sizes before opening a file.

```
gh api "repos/OWNER/REPO/git/trees/SHA:context" --jq ".tree[] | [.type, .size, .path]"
```

Never list a folder with the contents endpoint: it lists at most 1,000 entries and does not say it stopped.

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

To find the record for a request without a key, search the index for the request's complete title first, matched literally, without `-l`, so the matching row prints: it has the title, the source id and a link to the file. Add the folder to the checkout first.

```
git -C "SCRATCH/pb-REPO-SHA7" grep -i -F -e "| [TITLE](" -- raw/jira/tickets/README.md
```

If exactly one row matches, open its file and check its source id and title. If none does, try the request's longest distinctive run of words; if many do, narrow with a rarer word, `--and -e "TERM2"`, and show at most five rows. Never choose a row only because it is newest.

## Large folders without a clone

List with the tree endpoint, one folder at a time. Count first:

```
gh api "repos/OWNER/REPO/git/trees/SHA:raw/jira/tickets" --jq ".tree | length"
```

For a small subtree, add `?recursive=1` to the URL. A recursive call stops at 100,000 entries or 7 MB. Check it with `--jq ".truncated"`; when it is true, list subfolders one at a time or use the sparse clone. Do not open a file of hundreds of KB whole: search it, or read a line range with your file tool.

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


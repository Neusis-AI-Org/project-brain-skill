# Updating the brain

Use this only when the user explicitly asks to add or change brain knowledge. You propose a change in a pull request. A person reviews and merges it, and an admin finalizes any rule.

Project Brain does not react to a pull request. It reads `main` only, so nothing takes effect until a human merges. Never push to `main`, and never merge the pull request yourself.

## What you may change

Edit only files under `context/`. Never edit machine-owned paths (see the end of `brain-layout.md`) or the body of a file with `inherited: company`, and never delete one. Never write `status: finalized`, `finalized_by` or `finalized_at`: finalizing is a Project Brain admin's decision, made in the Context tab.

- A file directly under `context/` (a rule, the PRD or an extra file) gets `status: draft` in its frontmatter. This holds even when you edit a file that was finalized: set `status: draft` and delete `finalized_by` and `finalized_at`. Merging that change takes the rule out of effect until an admin finalizes it again. For a company rule the company text applies meanwhile. For `prd.md` or an extra file, nothing applies. Say so in the pull request.
- To propose a project-specific version of a company rule, replace that file with your own text, set `status: draft` and leave out the `inherited: company` line, and say in the pull request that it is an override proposal. You cannot change the company-wide text from the brain; point the user to a Project Brain admin.
- A record in a subfolder needs no status. When you add one, put it in the right folder with the right name (see `brain-layout.md`) and start it with flat frontmatter in the style of its neighbours:

  ```
  ---
  title: Short title
  created_at: 2026-12-03T14:05:00Z
  updated_at: 2026-12-03T14:05:00Z
  tags: [topic]
  source: agent
  ---
  ```

  Copy the other keys from a sibling record of the same kind when there is one. Use today's date in UTC. Do not invent facts: cite the source (a ticket, a page, a person who told the user) in the text.

If the user asks to change `agent-guide.md` or its Team Notes, do not; tell them to do it by hand.

## Steps

1. Resolve the brain as in full-workflow.md, including the public-brain and owner check. Look at `viewerPermission` from `gh repo view`. Only WRITE, MAINTAIN and ADMIN can push a branch. For READ or TRIAGE, tell the user they cannot push to this brain, give them the proposed text instead, and stop.
2. Clone it as in `access-and-search.md` and look at the neighbouring files so you match their style. Create a branch:

   ```
   git -C "SCRATCH/pb-REPO-SHA7" checkout -b knowledge-update/SHORT-SLUG
   ```

3. Make the edits with your file tool.
4. Stage and commit. Keep the message on one line, with no quotes, dollar signs or backticks. For anything longer, write it to a file and use `git commit -F`. If commit says the author identity is unknown, ask the user to set `user.name` and `user.email`.

   ```
   git -C "SCRATCH/pb-REPO-SHA7" add context
   ```

   ```
   git -C "SCRATCH/pb-REPO-SHA7" commit -m "Add decision on job queue"
   ```

5. Push the branch:

   ```
   git -C "SCRATCH/pb-REPO-SHA7" push -u origin knowledge-update/SHORT-SLUG
   ```

6. With your file tool, write the description to `SCRATCH/pr-body-SHORT-SLUG.md`. Say what changed and why, name the sources, list each rule file you set to draft, and say that an admin must finalize it in Project Brain. Add that records changed here may not show in Project Brain's Knowledge tab, because the repository is the source of truth.
7. Open the pull request. `--head` stops gh from asking where to push or offering a fork:

   ```
   gh pr create --repo OWNER/REPO --base main --head knowledge-update/SHORT-SLUG --title "Short title" --body-file "SCRATCH/pr-body-SHORT-SLUG.md"
   ```

8. Give the user the pull request URL and stop. Do not wait for it or merge it.


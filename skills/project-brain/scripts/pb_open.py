#!/usr/bin/env python3
"""Open the Project Brain for the work in one call: the record of the work and the rules in effect.

Run by the skill (SKILL.md, "Start here") from the code repository, with the work's ticket key or its complete title:

    python3 -I "BASE/scripts/pb_open.py" "TITLE OR KEY"

It does, with the installed gh and git only, what SKILL.md's full route (references/full-workflow.md) has the agent do
one call at a time: read and validate `.project-brain.json`, check the brain's visibility and owner against the code
repository's origin, resolve `main` once, sparse-clone the brain's tickets and rules into a temporary folder named for
the commit (reused when it is already there at that commit), find the ticket by its key or by its exact title in the
ticket index (or by the one title nearly the same, marked so), and print the ticket, the titles of the tickets it
names, and every rule in effect in full. The agent sees two calls (the skill and this) in
place of a dozen, and never the index's unrelated rows.

Read-only: it never writes to the code repository or pushes to the brain, and never runs anything the brain holds. Any
case it does not handle prints `fallback: <why>` (or `stop: <why>` when the full route would stop too) and exits
non-zero, and the agent follows the full route. Python 3.8+ standard library only; installed files are mode 0644, so it
is run through python3, never as an executable.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

TICKETS = "raw/jira/tickets"
INDEX = TICKETS + "/README.md"
KEY = re.compile(r"\b([A-Z][A-Z0-9_]+-[0-9]+)\b")
# SKILL.md's whole-string rule for the marker's repository (Resolve the brain, step 2)
REPO = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,38}/(?!\.{1,2}$)(?!-)[A-Za-z0-9_.-]{1,100}")
PLACEHOLDERS = {"your-org/your-project-brain", "owner/project-brain-repo"}
COMPANY = ("company-instructions.md", "coding-style.md", "compliance.md", "testing.md")
BIG = 100_000            # the skill's "do not open a file over about 100 KB whole"
SHOWN = 5                # candidates printed when the title does not pick one ticket
CLOSE = 0.85             # a title this close to the request (shared words over the longer of the two) is printed whole,
FAR = 0.6                # marked as not exact, when no other title comes nearer to it than this
NAMED = 8                # tickets the record names, listed by title
BLOCK = "<!-- project-brain:context start -->"


class Stop(Exception):
    """A case for the full route: `kind` is `fallback` (follow it) or `stop` (it would stop too: report)."""

    def __init__(self, kind: str, why: str):
        super().__init__(why)
        self.kind = kind


def run(args, cwd=None, timeout=300) -> str:
    try:
        r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=timeout)
    except FileNotFoundError:
        raise Stop("stop", f"{args[0]} is not installed: install it (gh: then run `gh auth login`)")
    except subprocess.TimeoutExpired:
        raise Stop("fallback", f"{' '.join(args[:3])} timed out")
    if r.returncode != 0:
        err = (r.stderr or r.stdout).strip().splitlines()
        tail = err[-1][:300] if err else ""
        if args[0] == "gh" and (r.returncode == 4 or "HTTP 401" in r.stderr):
            raise Stop("stop", "gh is not signed in: ask the user to run `gh auth login`")
        raise Stop("fallback", f"{' '.join(args[:3])} exit {r.returncode}: {tail}")
    return r.stdout


def words(s: str) -> list:
    """A title as its words: letters and digits, case folded, a leading `[KEY-1]` dropped. Punctuation, Markdown
    escapes and quoting never decide a match."""
    s = re.sub(r"^\s*(\[[A-Z][A-Z0-9_]+-[0-9]+\]\s*)+", "", s)
    return re.findall(r"[^\W_]+", s.casefold())


def frontmatter(text: str) -> dict:
    """The flat `key: value` lines of a leading `---` block; values unquoted. Enough for status, inherited, title and
    source_id, which is all this reads."""
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    out = {}
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*?)\s*$", line)
        if m:
            v = m[2]
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                try:
                    v = json.loads(v) if v[0] == '"' else v[1:-1]
                except ValueError:
                    v = v[1:-1]
            out[m[1]] = v
    return out


def marker(root: Path) -> str:
    f = root / ".project-brain.json"
    if not f.is_file():
        raise Stop("stop", "no .project-brain.json at the repository root: there is no brain to consult")
    if f.is_symlink() or f.stat().st_size > 8192:
        raise Stop("stop", "invalid .project-brain.json")

    def unique(pairs):
        if len(pairs) != len(dict(pairs)):
            raise ValueError("duplicate key")
        return dict(pairs)

    try:
        m = json.loads(f.read_text(encoding="utf-8"), object_pairs_hook=unique)
        repo = m["repository"]
    except (ValueError, KeyError, TypeError):
        raise Stop("stop", "invalid repository in .project-brain.json")
    if not isinstance(repo, str) or not REPO.fullmatch(repo) or repo.lower() in PLACEHOLDERS:
        raise Stop("stop", "invalid repository in .project-brain.json")
    if m.get("defaultBranch", "main") != "main":
        print(f"note: the marker names branch {m['defaultBranch']!r}; a brain always uses main (tell the user)")
    return repo


def trust(root: Path, repo: str) -> tuple:
    """(nameWithOwner, `ok` or `ask: <why>`): SKILL.md's step 5."""
    try:
        v = json.loads(run(["gh", "repo", "view", repo, "--json", "nameWithOwner,isPrivate"]))
    except Stop as e:
        if re.search(r"HTTP 40[34]|Could not resolve|not found", str(e), re.I):
            raise Stop("stop", f"GitHub reports no access to {repo}: the signed-in account is not a member, the "
                               "organization needs SSO authorization, or the marker's name is wrong")
        raise
    name = v["nameWithOwner"]
    try:
        origin = run(["git", "-C", str(root), "remote", "get-url", "origin"]).strip()
    except Stop:
        origin = ""
    m = re.match(r"^(?:https://(?:[^@/]+@)?github\.com/|git@github\.com:|ssh://git@github\.com/)([^/]+)/", origin, re.I)
    why = []
    if not v.get("isPrivate"):
        why.append("the brain is public")
    if not m:
        why.append("the code repository has no GitHub origin")
    elif m[1].lower() != name.split("/")[0].lower():
        why.append(f"its owner differs from the code repository's ({m[1]})")
    return name, ("ask: " + "; ".join(why)) if why else "ok"


def clone(name: str, sha: str) -> Path:
    """The brain at `sha`, tickets and rules checked out, in the temporary folder the full route names
    (SCRATCH/pb-REPO-SHA7): reused when it is already there at that commit, else cloned beside it."""
    base = Path(tempfile.gettempdir())
    repo = name.split("/")[1]
    for n in range(10):
        d = base / (f"pb-{repo}-{sha[:7]}" + (f"-{n}" if n else ""))
        if d.exists():
            try:
                if run(["git", "-C", str(d), "rev-parse", "HEAD"]).strip() == sha:
                    run(["git", "-C", str(d), "sparse-checkout", "set", "--cone", TICKETS, "context"])
                    return d
            except Stop:
                pass
            continue
        run(["gh", "repo", "clone", name, str(d), "--", "--depth", "1", "--branch", "main", "--filter=blob:none",
             "--sparse", "-c", "core.longpaths=true"], timeout=600)
        run(["git", "-C", str(d), "sparse-checkout", "set", "--cone", TICKETS, "context"], timeout=600)
        head = run(["git", "-C", str(d), "rev-parse", "HEAD"]).strip()
        if head != sha:
            raise Stop("fallback", f"main moved from {sha[:7]} to {head[:7]} during the lookup: run it again")
        return d
    raise Stop("fallback", f"no free folder for the clone in {base}")


def rows(index: str) -> list:
    """The index's ticket rows as (title, file under TICKETS, source id), as the organizer writes them:
    `| [<title>](<file>) | <KEY> | <status> | <updated> |`, a pipe in a title escaped `\\|`."""
    out = []
    for line in index.splitlines():
        if not line.startswith("| ["):
            continue
        m = re.match(r"^\| \[(.*)\]\(([^()\s]+)\) \| ((?:[^|\\]|\\.)*?) \|", line)
        if not m:
            continue
        rel = urllib.parse.unquote(m[2])
        if rel.startswith("/") or ".." in Path(rel).parts or not rel.endswith(".md"):
            continue
        out.append((m[1].replace("\\|", "|"), rel, m[3].strip()))
    return out


def plain(title: str) -> list:
    """The title's words without the organizer's " (archived)" mark (project-brain #418), so an archived ticket's
    exact title still matches."""
    w = words(title)
    return w[:-1] if title.rstrip().endswith("(archived)") and w[-1:] == ["archived"] else w


def find(index_rows: list, brain: Path, query: str) -> tuple:
    """(how, chosen row or None, candidates). By key first (a row whose source id is the key, or KEY.md); else the
    exact title, words compared in order; else the one title holding the whole query as a run of words; else the
    titles ranked by how rare the query's words they share are, for the agent to choose from."""
    keys = KEY.findall(query)
    if keys:
        k = keys[0]
        hit = [r for r in index_rows if r[2] == k]
        if len(hit) == 1:
            return "key", hit[0], []
        if (brain / TICKETS / f"{k}.md").is_file():
            return "key", ("", f"{k}.md", k), []
    q = words(query)
    if not q:
        raise Stop("fallback", "the title has no letters or digits: search the index by hand")
    exact = [r for r in index_rows if plain(r[0]) == q]
    if len(exact) == 1:
        return "exact title", exact[0], []
    if len(exact) > 1:
        return "several exact titles", None, exact[:SHOWN]

    def holds(t):
        return any(t[i:i + len(q)] == q for i in range(len(t) - len(q) + 1))

    within = [r for r in index_rows if holds(plain(r[0]))]
    if len(within) == 1:
        return "the whole title within one ticket's title", within[0], []
    pool = within or index_rows
    df = {}
    for r in pool:
        for w in set(plain(r[0])):
            df[w] = df.get(w, 0) + 1
    n = len(pool)
    scored = []
    for r in pool:
        t = set(plain(r[0]))
        s = sum(math.log((n + 1) / (df[w] + 0.5)) for w in set(q) if w in t)
        if s > 0:
            scored.append((-s, r[1], r))
    scored.sort()
    return ("no exact title" if not within else "several titles hold it"), None, [x[2] for x in scored[:SHOWN]]


def closest(cands: list, query: str):
    """The one candidate whose title is nearly the request's (a typo, a dropped word), or None: at least CLOSE alike,
    every other candidate at most FAR. The caller marks it as not exact, so the agent confirms it is the work."""
    q = set(words(query))

    def alike(r):
        t = set(plain(r[0]))
        return len(q & t) / max(len(q), len(t), 1)

    near = sorted(cands, key=alike, reverse=True)
    if near and alike(near[0]) >= CLOSE and all(alike(r) <= FAR for r in near[1:]):
        return near[0]
    return None


def named(text: str, own: str, index_rows: list) -> list:
    """The index rows of the tickets the record's text names, in the order it names them, its own key left out. A key
    with no row in this brain is not listed."""
    by = {r[2]: r for r in index_rows}
    out = []
    for k in KEY.findall(text):
        if k != own and k in by and by[k] not in out:
            out.append(by[k])
    return out


def rules(brain: Path) -> tuple:
    """(in effect, drafts): the Markdown files directly under context/. In effect: `status: finalized`, or one of the
    four company files marked `inherited: company` (Project Brain's copy of the company rule, which applies)."""
    on, off = [], []
    d = brain / "context"
    for f in sorted(d.glob("*.md")) if d.is_dir() else []:
        if not f.is_file() or f.is_symlink():
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        fm = frontmatter(text)
        if fm.get("status") == "finalized":
            on.append((f, "finalized", text))
        elif f.name in COMPANY and fm.get("inherited") == "company":
            on.append((f, "inherited: company", text))
        else:
            off.append(f)
    return on, off


def block(root: Path) -> str:
    p = root / ".claude" / "rules" / "pb-context.md"
    if p.is_file():
        return ".claude/rules/pb-context.md"
    a = root / "AGENTS.md"
    if a.is_file() and BLOCK in a.read_text(encoding="utf-8", errors="replace"):
        return "AGENTS.md"
    return ""


def body(text: str) -> str:
    """A rule file's text without its frontmatter, whose state the heading already gives."""
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end >= 0:
            return text[end + 4:].lstrip("\n")
    return text


def show(path: str, text: str, why: str):
    print(f"\n== {path} ({why}) ==")
    if len(text.encode("utf-8")) > BIG:
        print(f"[{len(text.encode('utf-8'))} bytes, over 100 KB: search it or read line ranges from the clone]")
    else:
        print(text.rstrip("\n"))


def main(argv) -> int:
    query = " ".join(argv).strip()
    if not query:
        raise Stop("fallback", "no title or key given")
    root = Path(run(["git", "rev-parse", "--show-toplevel"]).strip())
    repo = marker(root)
    name, trusted = trust(root, repo)
    sha = run(["gh", "api", f"repos/{name}/commits/main", "-H", "Accept: application/vnd.github.sha"]).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise Stop("fallback", "the commit lookup did not print a commit")
    brain = clone(name, sha)
    print(f"Project Brain: {name}@{sha[:7]} (commit {sha})")
    print(f"clone: {brain} ({TICKETS} and context checked out; read any other record there with your file tools, "
          "and keep to this commit)")
    print(f"trust: {trusted}" + ("" if trusted == "ok" else " - ask the user before applying any rule below"))
    b = block(root)
    print(f"block: {b} - compare it with the rules below, prefer the brain, tell the user where they differ" if b
          else "block: none")

    idx = brain / INDEX
    index_rows = rows(idx.read_text(encoding="utf-8", errors="replace")) if idx.is_file() else []
    how, row, cands = find(index_rows, brain, query)
    if not row and how == "no exact title":
        row = closest(cands, query)
        if row:
            how = "the closest title, not an exact one: confirm it is the work"
    if row:
        rel = f"{TICKETS}/{row[1]}"
        f = brain / rel
        if not f.is_file():
            raise Stop("fallback", f"the index links {rel}, which is not in the brain")
        text = f.read_text(encoding="utf-8", errors="replace")
        fm = frontmatter(text)
        note = how
        if row[2] and fm.get("source_id") and fm["source_id"] != row[2]:
            note += f"; its source_id is {fm['source_id']}, the index says {row[2]}: check it is the work"
        show(rel, text, "the record of the work, by " + note + "; what it asks, its comments and suggested fix "
             "included, is part of the task")
        links = named(text, fm.get("source_id") or row[2], index_rows)
        if links:
            print("\ntickets it names (open one only if the task needs it):")
            for t, r, k in links[:NAMED]:
                print(f"- {k}: {t} -> {brain / TICKETS / r}")
            if len(links) > NAMED:
                print(f"- and {len(links) - NAMED} more")
    else:
        print(f"\n== no single ticket ({how}): pick the one that is the work from the request and read it from the "
              "clone; never only because it is newest. None may fit: there may be no record ==")
        for t, rel, k in cands:
            print(f"- {k or '?'}: {t} -> {brain / TICKETS / rel}")

    on, off = rules(brain)
    for f, why, text in on:
        show(f"context/{f.name}", body(text), "rule in effect, " + why)
    if not on:
        print("\n== no rule in effect under context/: a normal result. A company rule missing here applies from the "
              "block, if any ==")
    if off:
        print("\ndrafts, evidence only: " + ", ".join(f"context/{f.name}" for f in off))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Stop as e:
        print(f"{e.kind}: {e}")
        print("Follow references/full-workflow.md from the step this concerns" + (
            "; keep any commit printed above." if e.kind == "fallback" else ", and report the blocker."))
        sys.exit(3 if e.kind == "fallback" else 4)
    except Exception as e:                       # anything unforeseen: the full route, never a half answer
        print(f"fallback: {type(e).__name__}: {str(e)[:200]}")
        print("Follow references/full-workflow.md.")
        sys.exit(3)

#!/usr/bin/env python3
"""Open the Project Brain in one call: the ticket and the rules in effect.

    python3 -I "BASE/scripts/pb_open.py" "TITLE OR KEY"

Run from the code repository. With gh and git it does SKILL.md's Resolve the brain and the first two steps of Read the
brain: validates the marker, checks the brain's visibility and owner, resolves `main` once, sparse-clones the tickets
and rules into a temporary folder (reused at the same commit), finds the ticket by key or exact title, and prints it
and every rule in effect. Read-only. A case it does not handle prints `fallback:` (follow SKILL.md from there) or
`stop:` (SKILL.md would stop too). Python 3.8+, standard library only.
"""
import json
import re
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

TICKETS = "raw/jira/tickets"
KEY = re.compile(r"\b[A-Z][A-Z0-9_]+-[0-9]+\b")
REPO = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,38}/(?!\.{1,2}$)(?!-)[A-Za-z0-9_.-]{1,100}")
PLACEHOLDERS = {"your-org/your-project-brain", "owner/project-brain-repo"}
COMPANY = {"company-instructions.md", "coding-style.md", "compliance.md", "testing.md"}
BIG = 100_000            # SKILL.md: do not open a file over about 100 KB whole


class Stop(Exception):
    def __init__(self, kind, why):
        super().__init__(why)
        self.kind = kind


def run(*args, timeout=600):
    try:
        r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    except FileNotFoundError:
        raise Stop("stop", f"{args[0]} is not installed")
    except subprocess.TimeoutExpired:
        raise Stop("fallback", f"{' '.join(args[:3])} timed out")
    if r.returncode:
        if args[0] == "gh" and (r.returncode == 4 or "HTTP 401" in r.stderr):
            raise Stop("stop", "gh is not signed in: ask the user to run `gh auth login`")
        err = (r.stderr.strip().splitlines() or [""])[-1][:300]
        raise Stop("fallback", f"{' '.join(args[:3])} exit {r.returncode}: {err}")
    return r.stdout.strip()


def marker(root):
    f = root / ".project-brain.json"
    if not f.is_file():
        raise Stop("stop", "no .project-brain.json at the repository root")

    def unique(pairs):
        if len(pairs) != len(dict(pairs)):
            raise ValueError("duplicate key")
        return dict(pairs)

    try:
        m = json.loads(f.read_text(encoding="utf-8"), object_pairs_hook=unique)
        repo = m["repository"]
        if not REPO.fullmatch(repo) or repo.lower() in PLACEHOLDERS:
            raise ValueError(repo)
    except (ValueError, KeyError, TypeError):
        raise Stop("stop", "invalid repository in .project-brain.json")
    if m.get("defaultBranch", "main") != "main":
        print("note: the marker names another branch; a brain always uses main (tell the user)")
    return repo


def trust(root, repo):
    """(nameWithOwner, why the user must be asked first, or "")."""
    v = json.loads(run("gh", "repo", "view", repo, "--json", "nameWithOwner,isPrivate"))
    name = v["nameWithOwner"]
    try:
        origin = run("git", "-C", str(root), "remote", "get-url", "origin")
    except Stop:
        origin = ""
    m = re.match(r"(?:https://(?:[^@/]+@)?|git@|ssh://git@)github\.com[:/]([^/]+)/", origin, re.I)
    if not v["isPrivate"]:
        return name, "the brain is public"
    if not m or m[1].lower() != name.split("/")[0].lower():
        return name, "the code repository's origin does not have the brain's owner"
    return name, ""


def clone(name, sha):
    d = Path(tempfile.gettempdir()) / f"pb-{name.split('/')[1]}-{sha[:7]}"
    if not d.exists():
        run("gh", "repo", "clone", name, str(d), "--", "--depth", "1", "--branch", "main", "--filter=blob:none",
            "--sparse", "-c", "core.longpaths=true", "-c", "core.symlinks=false")     # a link in the brain stays text
    if run("git", "-C", str(d), "rev-parse", "HEAD") != sha:
        raise Stop("fallback", f"{d} is not at {sha[:7]}: clone into another folder")
    run("git", "-C", str(d), "sparse-checkout", "set", "--cone", TICKETS, "context")
    return d


def words(title):
    """A title as its words, so case, punctuation and Markdown escapes never decide a match."""
    return re.findall(r"[^\W_]+", re.sub(r" \(archived\)$", "", title).casefold())


def find(index, query):
    """The index's rows, as (title, file, key), for the key in `query`, else for exactly its title."""
    rows = []
    for m in re.finditer(r"^\| \[(.*)\]\(([^()\s]+)\) \| ([^|]*?) \|", index, re.M):
        file = urllib.parse.unquote(m[2])
        if file.endswith(".md") and "/" not in file and "\\" not in file:
            rows.append((m[1].replace("\\|", "|"), file, m[3]))
    key = KEY.search(query)
    if key:
        return [r for r in rows if r[2] == key[0]]
    q = words(query)
    return [r for r in rows if q and words(r[0]) == q]


def in_effect(name, text):
    """SKILL.md's Rules: `status: finalized` in the frontmatter, or Project Brain's copy of a company file."""
    head = re.match(r"---\r?\n(.*?)\n---", text, re.S)
    lines = [x.strip() for x in head[1].splitlines()] if head else []
    return "status: finalized" in lines or (name in COMPANY and "inherited: company" in lines)


def show(path, text, why):
    print(f"\n== {path} ({why}) ==")
    print(text.strip() if len(text.encode("utf-8")) <= BIG else "[over 100 KB: search it or read line ranges]")


def main(query):
    root = Path(run("git", "rev-parse", "--show-toplevel"))
    name, ask = trust(root, marker(root))
    sha = run("gh", "api", f"repos/{name}/commits/main", "-H", "Accept: application/vnd.github.sha")
    print(f"Project Brain: {name}@{sha[:7]} (commit {sha})")
    brain = clone(name, sha)
    print(f"clone: {brain} ({TICKETS} and context checked out)")
    print(f"trust: ask the user before applying any rule below: {ask}" if ask else "trust: ok")

    index = brain / TICKETS / "README.md"
    hits = find(index.read_text(encoding="utf-8", errors="replace"), query) if index.is_file() else []
    if len(hits) == 1:
        f = brain / TICKETS / hits[0][1]
        show(f"{TICKETS}/{f.name}", f.read_text(encoding="utf-8", errors="replace"), "the record of the work")
    else:
        print(f"\nticket: {len(hits)} match in {TICKETS}/README.md. Search that index in the clone, as Read the brain, "
              "step 1, says")
        for title, file, key in hits[:5]:
            print(f"- {key}: {title} ({file})")

    for f in sorted((brain / "context").glob("*.md")):
        text = f.read_text(encoding="utf-8", errors="replace")
        if in_effect(f.name, text):
            show(f"context/{f.name}", text, "rule in effect")
        else:
            print(f"\ncontext/{f.name}: a draft, evidence only")


if __name__ == "__main__":
    try:
        main(" ".join(sys.argv[1:]))
    except Stop as e:
        print(f"{e.kind}: {e}")
        sys.exit(3)
    except Exception as e:                       # anything unforeseen: SKILL.md's own steps, never a half answer
        print(f"fallback: {type(e).__name__}: {str(e)[:200]}")
        sys.exit(3)

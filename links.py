"""Linked accounts: which Discord and Twitch accounts belong to the same person, so they get one spot on the wall.

The list is private (this repository is public), so it lives in the WALL_ACCOUNT_LINKS secret and never in a commit or a log.
One person per line, their accounts separated by spaces:
    discord:<user id> twitch:<user id>   # optional note

Run "python links.py" on your own PC to list sign-ups with similar names that aren't linked yet. It reads state/roster.json and,
if you have one, account-links.txt (your own copy of the secret, ignored by git). It only suggests: nothing is merged by name.
"""
import difflib, json, re, sys, unicodedata
from pathlib import Path

ACCOUNT = re.compile(r"(discord|twitch):\d+")
SIMILAR = 0.85  # how alike two names must be to be suggested (1 = identical)


def parse_links(text):
    """Returns {account: every account of that person}. Bad lines are skipped and reported by number only (logs are public)."""
    groups = {}
    for n, line in enumerate((text or "").splitlines(), 1):
        ids = line.split("#")[0].lower().split()
        if not ids: continue
        if len(set(ids)) < 2 or not all(ACCOUNT.fullmatch(i) for i in ids):
            print(f"::warning::Account links: line {n} is not 'discord:<id> twitch:<id>', skipped"); continue
        person = frozenset(ids).union(*(groups.get(i, ()) for i in ids))
        for i in person: groups[i] = person
    return groups


def plain(name):
    return "".join(c for c in unicodedata.normalize("NFKC", name).casefold() if c.isalnum())


def possible_duplicates(members, links):
    """Discord/Twitch pairs with similar names that aren't linked. Suggestions only: two people can share a name."""
    out = []
    for d, dv in members.items():
        if not d.startswith("discord:"): continue
        for t, tv in members.items():
            if not t.startswith("twitch:") or t in links.get(d, ()): continue
            a, b = plain(dv.get("name", "")), plain(tv.get("name", ""))
            if a and b and difflib.SequenceMatcher(None, a, b).ratio() >= SIMILAR: out.append((d, t))
    return sorted(out)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root = Path(__file__).parent
    members = json.loads((root / "state" / "roster.json").read_text("utf-8"))["members"]
    mine = root / "account-links.txt"
    pairs = possible_duplicates(members, parse_links(mine.read_text("utf-8-sig") if mine.exists() else ""))
    if not pairs: print("No unlinked sign-ups with similar names."); return
    print("Similar names. Add a line to account-links.txt only if you know it's the same person:\n")
    for d, t in pairs: print(f"{d} {t}   # {members[d]['name']} / {members[t]['name']}")


if __name__ == "__main__":
    main()

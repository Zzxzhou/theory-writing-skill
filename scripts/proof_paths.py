"""Find reusable proof paths and save checked, portable Markdown attempts."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
BUILTINS = ROOT / "references" / "proof-paths"


def collection(override):
    setting = ROOT / "proof-path-store.local"
    if override is None:
        if not setting.is_file():
            return None
        override = Path(setting.read_text(encoding="utf-8").strip())
    if not override.is_absolute():
        raise ValueError("Use one absolute directory path for the personal collection")
    store = override.resolve()
    if ROOT == store or ROOT in store.parents or store in ROOT.parents:
        raise ValueError("Use a separate directory outside the skill for personal paths")
    return store


def search(directory, terms):
    """Rank paths by the number of matching phrases, including failed variants."""
    phrases = {term.casefold() for term in terms}
    for path in directory.rglob("*.md"):
        if directory not in path.resolve().parents:
            continue
        try:
            note = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            print("Skipping unreadable note:", path, exc, file=sys.stderr)
            continue
        haystack = (str(path.relative_to(directory)).replace("-", " ") + "\n" + note).casefold()
        score = sum(phrase in haystack for phrase in phrases)
        if score:
            yield score, path, note.splitlines()[0] if note else ""


def check_note(note):
    if not re.match(r"^# .*\S", note):
        raise ValueError("Start with a Markdown title")
    statuses = re.findall(r"^Status: (.*)$", note, re.MULTILINE)
    if len(statuses) != 1 or statuses[0] not in {"verified", "failed", "partial"}:
        raise ValueError("Supply Status: verified, failed or partial")
    required = ["Match", "Conditions", "Argument", "Evidence and outcome"]
    if statuses[0] == "failed":
        required.extend(["First failure", "Repair"])
    if statuses[0] == "partial":
        required.append("Next test")
    parts = re.split(r"^## (.+)$", note, flags=re.MULTILINE)
    sections = dict(zip(parts[1::2], parts[2::2]))
    for heading in required:
        if not sections.get(heading, "").strip():
            raise ValueError("Missing or empty section: " + heading)


def record(store, mechanism, note):
    if store is None or not store.is_dir():
        raise ValueError("Configure an existing personal directory before recording")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", mechanism):
        raise ValueError("Use a lowercase hyphenated mechanism name")
    note = note.strip() + "\n"
    check_note(note)
    folder = store / mechanism
    if folder.is_symlink():
        raise ValueError("Use a directory inside the personal collection")
    folder.mkdir(mode=0o700, exist_ok=True)
    data = note.encode("utf-8")
    destination = folder / (hashlib.sha256(data).hexdigest() + ".md")
    # Publish only complete notes. Concurrent retries cannot replace a prior attempt.
    with tempfile.NamedTemporaryFile(dir=folder) as temp:
        temp.write(data)
        temp.flush()
        try:
            os.link(temp.name, destination)
        except FileExistsError:
            if destination.is_symlink() or destination.read_bytes() != data:
                raise ValueError("Existing note differs. Inspect " + str(destination))
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", type=Path, help="Override the local collection")
    commands = parser.add_subparsers(dest="action", required=True)
    lookup = commands.add_parser("search")
    lookup.add_argument("terms", nargs="+")
    write = commands.add_parser("record")
    write.add_argument("mechanism")
    write.add_argument("note", type=Path, help="Reviewed Markdown file")
    args = parser.parse_args()
    try:
        if args.action == "record":
            store = collection(args.store)
            print(record(store, args.mechanism, args.note.read_text(encoding="utf-8")))
            return
        hits = list(search(BUILTINS, args.terms))
        try:
            store = collection(args.store)
            if store and store.is_dir():
                hits.extend(search(store, args.terms))
            elif store:
                print("Personal collection unavailable:", store, file=sys.stderr)
        except (ValueError, OSError) as exc:
            print("Personal collection unavailable:", exc, file=sys.stderr)
        for score, path, title in sorted(hits, key=lambda hit: (-hit[0], hit[1])):
            print(f"{score}\t{path}\t{title}")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

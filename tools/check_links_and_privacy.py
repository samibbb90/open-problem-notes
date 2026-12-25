#!/usr/bin/env python3
"""Look for private data, broken links and missing parts before this repository is published.

    python3 tools/check_links_and_privacy.py
    python3 tools/check_links_and_privacy.py --words FILE     also search for the words listed in FILE
    python3 tools/check_links_and_privacy.py --history        also search all earlier commits

1. Private data in all files, also in zip and gz files and in the metadata of pictures, videos and
   PDF files (the pages of a PDF file are not read): folders of a personal computer, e-mail
   addresses, keys and tokens.  FILE is your own list, one word or phrase per line; # starts a
   comment line, and * at the end of a word stands for any ending.  Words with less than five
   letters are only searched in text, because they occur by chance in the data of a picture; the
   same is true for e-mail addresses with only one or two letters before the @ or after it.
   Keep this list outside the repository.
2. Links and pictures in all Markdown files: a relative link must lead to an existing file, written
   with the same capital letters, and to an existing heading; a picture must have a description.
3. Every folder notes/<name>/ must have a README.md with all parts in the usual order, the published
   files and the animation, and the front page must link to it.

The files in zenodo/ and unpacked/ are exact copies of published files.  What is found there is
printed as a NOTE and is not counted as a problem, because it cannot be changed here.

Exit status: 0 = no problem found, 1 = at least one problem, 2 = the check could not be made.
Python 3.8 or later, nothing to install, no network.
"""
import argparse
import gzip
import json
import re
import subprocess
import sys
import zipfile
import zlib
from io import BytesIO
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
IGNORED = {".git", ".DS_Store", "__pycache__", "media_build"}   # the same names as in .gitignore
PUBLISHED = re.compile(r"notes/[^/]+/(zenodo|unpacked)/")

PRIVATE = [
    ("folder of a personal computer",
     r"(?<![\w.-])/(?:Users|home)/[A-Za-z0-9._-]+|\b[A-Za-z]:\\+Users\\+[\w.-]+|/private/(?:tmp|var)\b|/var/folders/\w+"),
    ("e-mail address",
     r"[\w.%+-]+@(?:[A-Za-z0-9-]+\.)+(?:com|org|net|edu|gov|int|info|app|dev|[A-Za-z]{2})\b"),
    ("key or token",
     r"\bgh[pousr]_\w{30,}|\bgithub_pat_\w{30,}|\bsk-[\w-]{20,}|\bxox[abprs]-[\w-]{10,}|\bAKIA[A-Z0-9]{16}\b|\bAIza[\w-]{30,}"
     r"|-----BEGIN [A-Z ]*PRIVATE KEY|(?i:access_token=|bearer )[\w.-]{20,}"
     r"|(?i:api_?key|secret|token|password)\w*[\"']?\s*[:=]\s*[\"'][^\"'\s]{12,}[\"']"),
]
HARMLESS = re.compile(r"noreply|no-reply|^git@", re.I)
BY_CHANCE = re.compile(r"[^@]{1,2}@|[^@]+@[^.]{1,2}\.\w+$")     # such short "addresses" occur by chance in the data of a video

# The parts of the README.md of a note, in this order.
PARTS = [
    ("a title", r"^# +\S"),
    ("the animation (media/animation.gif) as a link to media/animation.mp4",
     r"\[!\[[^\]]+\]\((?:\./)?media/animation\.gif[^)]*\)\]\((?:\./)?media/animation\.mp4\)"
     r"|<a [^>]*media/animation\.mp4[^>]*>\s*<img [^>]*media/animation\.gif"),
    ("the line 'What you see'", r"what you see"),
    ("The question", r"^#+ +the question"),
    ("The result", r"^#+ +the result"),
    ("The main idea", r"^#+ +the main idea"),
    ("Proved by hand / by computer", r"^#+ .*by hand.*computer|^#+ .*by computer.*hand"),
    ("Check it yourself", r"^#+ +check it yourself"),
    ("What is not claimed", r"^#+ +what is not claimed"),
    ("Earlier work and credit", r"^#+ +earlier work"),
    ("Questions for an expert", r"^#+ +questions for an expert"),
    ("Status, version, files, citation", r"^#+ +status"),
]
FILES_OF_A_NOTE = ["README.md", "animation/scene.py", "media/animation.gif", "media/animation.mp4", "media/still.png"]

problems, notes = [], []


def report(name, text, line=None):
    """Remember one finding; findings in published files are only notes."""
    where = f"{name}:{line}" if line else name
    (notes if PUBLISHED.match(name) else problems).append(f"{where}: {text}")


def git(*arguments, **more):
    return subprocess.run(["git", "-C", str(ROOT), *arguments], check=True, capture_output=True, **more).stdout


def repository_files():
    """The names of all files that git has or would add; without git, of all files that are not ignored."""
    try:
        if Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve() == ROOT:
            names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard").decode().split("\0")
            return sorted({name for name in names if name and (ROOT / name).is_file()})
    except (OSError, subprocess.CalledProcessError):
        pass
    names = [path.relative_to(ROOT) for path in ROOT.rglob("*") if path.is_file()]
    return sorted(name.as_posix() for name in names if not IGNORED.intersection(name.parts) and name.suffix != ".pyc")


# ---- 1. private data -----------------------------------------------------------------------------

def word_pattern(word):
    """Whole words only, capital letters do not matter, * at the end stands for any ending."""
    stem = word.rstrip("*")
    start = r"(?<!\w)" if re.match(r"\w", stem) else ""
    end = r"\w*" if word.endswith("*") else r"(?!\w)" if re.search(r"\w$", stem) else ""
    return start + re.escape(stem) + end


def is_text(data):
    try:
        return "\0" not in data.decode("utf-8")
    except UnicodeDecodeError:
        return False


def text_of(data):
    """The text of a text file; of other data everything that looks like text."""
    if is_text(data):
        return data.decode("utf-8")
    pieces = re.findall(rb"[\x20-\x7e]{6,}", data)
    pieces += [piece[1:] for piece in pieces]   # the first character may be a length and not text
    pieces += [piece.replace(b"\0", b"") for piece in re.findall(rb"(?:[\x20-\x7e]\0){6,}", data)]
    return b"\n".join(pieces).decode("ascii")


def texts_in(data):
    """The text of a file and of everything packed inside it, as pairs (text, is it surely text?)."""
    yield text_of(data), is_text(data)
    try:
        if data.startswith(b"\x1f\x8b"):
            yield from texts_in(gzip.decompress(data))
        elif data.startswith(b"PK\x03\x04"):
            with zipfile.ZipFile(BytesIO(data)) as archive:
                yield "\n".join(archive.namelist()), True
                for item in archive.infolist():
                    yield from texts_in(archive.read(item))
    except (OSError, EOFError, zlib.error, zipfile.BadZipFile) as error:
        yield f"unreadable archive: {error}", True
    if data.startswith(b"%PDF-"):
        for stream in re.findall(rb"stream\r?\n(.*?)endstream", data, re.S):
            try:
                content = zlib.decompressobj().decompress(stream)
                yield text_of(content), is_text(content)
            except zlib.error:
                pass   # a font or a picture in another format
        for code in re.findall(rb"<FEFF([0-9A-Fa-f\s]+)>", data):
            digits = re.sub(rb"\s", b"", code).decode()
            yield bytes.fromhex(digits[:len(digits) // 4 * 4]).decode("utf-16-be", "replace"), True
    if data.startswith(b"\x89PNG"):
        for packed in re.findall(rb"(?:zTXt|iTXt)[^\0]*\0.{0,40}?(\x78[\x01\x5e\x9c\xda].*)", data, re.S):
            try:
                yield text_of(zlib.decompressobj().decompress(packed)), True
            except zlib.error:
                pass


def search_private(name, data, patterns, lines=True):
    """Report all private data in one file, each finding once, with the line if it is a text file."""
    seen, lines = set(), lines and is_text(data)
    for number, (text, sure) in enumerate(texts_in(data)):
        for label, pattern, short in patterns:
            for match in pattern.finditer(text) if sure or not short else ():
                found = match.group().strip()
                if HARMLESS.search(found) or (label, found) in seen or (not sure and label == "e-mail address" and BY_CHANCE.match(found)):
                    continue
                seen.add((label, found))
                line = text.count("\n", 0, match.start()) + 1 if lines and number == 0 else None
                shown = found[:16] + "..." if label == "key or token" else found[:80]   # never print a whole key
                report(name, f"{label}: {shown}", line)


def search_history(patterns):
    """Report private data in all commits: messages, authors, and every version of every file."""
    log = git("log", "--all", "--format=commit %h%n%an <%ae>%n%cn <%ce>%n%B")
    search_private("(names and messages of the commits)", log, patterns, lines=False)
    names = dict(line.split(" ", 1) for line in git("rev-list", "--objects", "--all").decode().splitlines() if " " in line)
    stream, count = BytesIO(git("cat-file", "--batch", input="\n".join(names).encode())), 0
    while True:
        header = stream.readline().split()
        if not header:
            return count
        data = stream.read(int(header[2]))
        stream.readline()
        if header[1] == b"blob":
            count += 1
            search_private(names[header[0].decode()] + " (in the history)", data, patterns, lines=False)


# ---- 2. links and pictures -------------------------------------------------------------------------

def blank(match):
    return re.sub(r"[^\n]", " ", match.group())


def without_blocks(text):
    """The text with code blocks and comments blanked out; the line numbers stay the same."""
    return re.sub(r"^ {0,3}(```+|~~~+).*?^ {0,3}\1[`~]*[ \t]*$|<!--.*?-->", blank, text, flags=re.S | re.M)


def anchors(text):
    """The names that GitHub gives to the headings of a page, and names that are set by hand."""
    names = set(re.findall(r"<[^>]+\b(?:id|name)=\"([^\"]+)\"", text))
    for heading in re.findall(r"^#{1,6}[ \t]+(.+?)[ \t]*#*$", without_blocks(text), re.M):
        heading = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
        name = first = re.sub(r"[^\w\- ]", "", heading.lower()).strip().replace(" ", "-")
        number = 0
        while name in names:
            number += 1
            name = f"{first}-{number}"
        names.add(name)
    return names


def problem_with_link(page, target, files):
    """What is wrong with a link on a page, or None.  Links to other sites are not checked."""
    if re.match(r"[A-Za-z][\w+.-]*:|//", target):
        return None
    address, _, anchor = target.partition("#")
    address, _, query = address.partition("?")
    if address.startswith("/"):
        return "starts with / and does not work on GitHub"
    # GitHub shows FOLDER/FILE at the address OWNER/REPOSITORY/blob/BRANCH/FOLDER/FILE.
    parts = ["OWNER", "REPOSITORY", "blob", "BRANCH", *Path(page).parent.parts]
    for part in unquote(address).split("/"):
        if part == "..":
            parts = parts[:-1]
        elif part not in ("", "."):
            parts.append(part)
    if parts[:2] == ["OWNER", "REPOSITORY"] and parts[2:3] == ["issues"]:
        template = re.search(r"(?:^|&)template=([^&]+)", query)
        if template and f".github/ISSUE_TEMPLATE/{template.group(1)}" not in files:
            return "there is no such form in .github/ISSUE_TEMPLATE"
        return None
    if parts[:4] != ["OWNER", "REPOSITORY", "blob", "BRANCH"]:
        return "leads out of the repository"
    goal = "/".join(parts[4:]) if address else page
    if goal not in files and goal and not any(name.startswith(goal + "/") for name in files):
        return "there is no such file or folder"
    if anchor and goal.lower().endswith(".md") and anchor not in anchors((ROOT / goal).read_text(encoding="utf-8")):
        return "there is no such heading"
    return None


def check_page(page, files):
    """Check all links and pictures of one Markdown file."""
    text = without_blocks((ROOT / page).read_text(encoding="utf-8"))
    text = re.sub(r"(`+)[^`\n]+\1", blank, text)
    links = []

    def picture(match):
        links.append((match.start(), match.group(2), match.group(1)))
        return "x" * len(match.group())

    goal = r"\(\s*<?([^\s()<>]+(?:\([^\s()<>]*\)[^\s()<>]*)*)>?(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)"
    rest = re.sub(r"!\[([^\]]*)\]" + goal, picture, text)
    links += [(match.start(), match.group(1), None) for match in re.finditer(r"(?<!!)\[[^\[\]]*\]" + goal, rest)]
    links += [(match.start(), match.group(1), None) for match in re.finditer(r"^ {0,3}\[[^\]]+\]:\s*<?([^\s<>]+)", rest, re.M)]
    for match in re.finditer(r"<(?:a|img|source|video)\b[^>]*>", rest, re.I):
        attributes = {key.lower(): value for key, _, value in re.findall(r"([\w-]+)\s*=\s*([\"'])(.*?)\2", match.group(), re.S)}
        alt = attributes.get("alt", "") if match.group().lower().startswith("<img") else None
        links += [(match.start(), attributes[key], alt) for key in ("href", "src", "poster") if key in attributes]
    for start, target, alt in sorted(links, key=lambda link: link[0]):
        line = text.count("\n", 0, start) + 1
        problem = problem_with_link(page, target, files)
        if problem:
            report(page, f"broken link {target} ({problem})", line)
        if alt is not None and len(alt.split()) < 3:
            report(page, f"picture without a description (alt text): {target}", line)


# ---- 3. the parts of every note --------------------------------------------------------------------

def check_note(name, files, front_page, records):
    folder = f"notes/{name}"
    for file in FILES_OF_A_NOTE:
        if f"{folder}/{file}" not in files:
            report(f"{folder}/{file}", "this file is missing")
    if not any(file.startswith(f"{folder}/zenodo/") for file in files):
        report(f"{folder}/zenodo", "the published files are missing")
    if not re.search(rf"\({re.escape(folder)}(?:/|/README\.md)?\)|href=\"{re.escape(folder)}(?:/|/README\.md)?\"", front_page):
        report("README.md", f"the front page has no link to {folder}")
    doi = records.get(name, {}).get("doi")
    if doi and doi not in front_page:
        report("README.md", f"the front page does not give the DOI of {folder}, {doi}")
    if f"{folder}/README.md" not in files:
        return
    text = without_blocks((ROOT / folder / "README.md").read_text(encoding="utf-8"))
    if doi and doi not in text:
        report(f"{folder}/README.md", f"the DOI of the record is missing: {doi}")
    last = -1
    for part, pattern in PARTS:
        places = [match.start() for match in re.finditer(pattern, text, re.I | re.M)]
        if not places:
            report(f"{folder}/README.md", f"missing part: {part}")
        elif max(places) < last:
            report(f"{folder}/README.md", f"part in the wrong place: {part}")
        else:
            last = min(place for place in places if place >= last)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--words", metavar="FILE", help="your own list of words that must not appear")
    parser.add_argument("--history", action="store_true", help="also search all commits (needs git)")
    options = parser.parse_args()
    patterns = [(label, re.compile(pattern), False) for label, pattern in PRIVATE]
    history = ""
    try:
        if options.words:
            lines = [line.strip() for line in Path(options.words).read_text(encoding="utf-8").splitlines()]
            words = [line for line in lines if line.strip("*") and not line.startswith("#")]
            if not words:
                raise ValueError("the list of words is empty")
            patterns += [("word of your list", re.compile(word_pattern(word), re.I), len(word.strip("*")) < 5) for word in words]
        files = repository_files()
        if "README.md" not in files:
            raise ValueError("no README.md was found, so this does not look like the repository")
        for name in files:
            search_private(name, name.encode(), patterns, lines=False)
            search_private(name, (ROOT / name).read_bytes(), patterns)
        if options.history:
            history = f" and {search_history(patterns)} files in the history"
        pages = [name for name in files if name.lower().endswith(".md") and not PUBLISHED.match(name)]
        for page in pages:
            check_page(page, set(files))
        front_page = (ROOT / "README.md").read_text(encoding="utf-8")
        listed = ROOT / "tools" / "zenodo_files.json"
        records = json.loads(listed.read_text(encoding="utf-8"))["notes"] if listed.is_file() else {}
        folders = sorted({name.split("/")[1] for name in files if name.count("/") > 1 and name.startswith("notes/")})
        for name in folders:
            check_note(name, set(files), front_page, records)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"CANNOT CHECK: {type(error).__name__}: {error}")
        return 2
    for text in dict.fromkeys(notes):
        print(f"NOTE     {text}  (published file)")
    for text in dict.fromkeys(problems):
        print(f"PROBLEM  {text}")
    done = f"{len(files)} files{history}, {len(pages)} Markdown pages, {len(folders)} notes"
    print(f"FAIL: {len(dict.fromkeys(problems))} problem(s) in {done}" if problems else f"PASS: {done}, no problem found")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

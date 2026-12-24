#!/usr/bin/env python3
"""Compare the published files in this repository with Zenodo.

Every folder notes/<name>/zenodo/ holds the exact files of one Zenodo record.  The list
tools/zenodo_files.json says which record this is, and which size and MD5 checksum Zenodo gives
for each file.  If a record contains a zip file, its contents are in notes/<name>/unpacked/, and
they are compared with the zip file.

    python3 tools/check_against_zenodo.py                compare the folders with the list
    python3 tools/check_against_zenodo.py --live         also ask Zenodo whether the list is right

    python3 tools/check_against_zenodo.py --add sphere-coverings=25584157
                                                         add a note to the list, or update it
    python3 tools/check_against_zenodo.py --add NAME=ID --from FOLDER
                                                         the same with saved answers of Zenodo,
                                                         FOLDER/<record id>/record.json

Exit status: 0 = everything agrees; 1 = something differs, is missing or does not belong there;
2 = the check could not be made (for example, no network).
Python 3.8 or later, nothing to install.  Only --live and --add use the network (public API, no login).
"""
import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES = ROOT / "notes"
LIST = ROOT / "tools" / "zenodo_files.json"
API = "https://zenodo.org/api/records/"
ABOUT = "Files of the Zenodo records in notes/*/zenodo/, with the sizes and MD5 checksums given by Zenodo. " \
        "Made by tools/check_against_zenodo.py --add; please do not edit by hand."
# Made by the operating system or by Python, never published (see also .gitignore).
JUNK = {".DS_Store", "__MACOSX", "__pycache__", "reproduce_logs"}


class CannotCheck(Exception):
    """The check could not be made; this says nothing about the files."""


def is_junk(name):
    return any(part in JUNK or part.startswith("._") for part in name.split("/"))


def files_below(folder):
    """All files in a folder as {relative name: path}, without junk.  Links to files are kept."""
    names = {path.relative_to(folder).as_posix(): path for path in folder.rglob("*")
             if path.is_symlink() or not path.is_dir()}
    return {name: path for name, path in sorted(names.items()) if not is_junk(name)}


# ---- the list ------------------------------------------------------------------------------------

def read_list():
    try:
        return json.loads(LIST.read_text(encoding="utf-8"))["notes"]
    except FileNotFoundError:
        return {}


def write_list(notes):
    text = json.dumps({"about": ABOUT, "notes": dict(sorted(notes.items()))}, indent=1, ensure_ascii=False)
    LIST.write_text(text + "\n", encoding="utf-8")


def entry_of(answer):
    """What we keep of an answer of the Zenodo API."""
    data, files = answer["metadata"], {}
    for file in sorted(answer["files"], key=lambda file: file["key"]):
        method, checksum = file["checksum"].split(":")
        if method != "md5":
            raise CannotCheck(f"Zenodo gives no MD5 checksum for {file['key']}, but {method}")
        files[file["key"]] = {"size": file["size"], "md5": checksum}
    return {"record": int(answer["id"]), "doi": answer["doi"], "title": data["title"],
            "version": data.get("version", ""), "date": data["publication_date"],
            "license": data["license"]["id"], "files": files}


def ask_zenodo(record):
    """The answer of the public API for one record, or None if there is no such record."""
    request = urllib.request.Request(API + str(record), headers={"User-Agent": "zenodo-file-check/1.0"})
    for attempt in range(1, 5):
        try:
            with urllib.request.urlopen(request, timeout=60) as reply:
                return json.load(reply)
        except urllib.error.HTTPError as error:
            if error.code in (404, 410):
                return None
            problem = error
        except (OSError, ValueError) as error:
            problem = error
        if attempt < 4:
            time.sleep(5 * attempt)
    raise CannotCheck(f"no usable answer from {API}{record}: {problem}")


def add_to_list(pairs, folder):
    notes = read_list()
    for pair in pairs:
        name, separator, record = pair.partition("=")
        if not separator or not name or not record.isdigit():
            raise CannotCheck(f"--add needs NAME=ID, for example sphere-coverings=25584157, and not {pair}")
        if folder:
            answer = json.loads((Path(folder) / record / "record.json").read_text(encoding="utf-8"))
        else:
            answer = ask_zenodo(record)
        if answer is None or str(answer["id"]) != record:
            raise CannotCheck(f"Zenodo has no record {record}")
        notes[name] = entry_of(answer)
        print(f"listed: {name}, record {record}, version {notes[name]['version']}, {len(notes[name]['files'])} files")
    write_list(notes)


# ---- the checks ----------------------------------------------------------------------------------

def extra(found, known, where):
    """One problem for every file that does not belong there, but only one for a whole folder."""
    folders = {}
    for name in sorted(set(found) - set(known)):
        parts = name.split("/")
        for length in range(1, len(parts)):
            folder = "/".join(parts[:length]) + "/"
            if not any(other.startswith(folder) for other in known):
                folders[folder] = folders.get(folder, 0) + 1
                break
        else:
            yield f"extra file, not in the {where}: {name}"
    for folder, number in folders.items():
        yield f"extra folder, not in the {where}: {folder} ({number} file{'s' * (number > 1)})"


def check_zenodo_folder(folder, listed):
    """Problems of the folder zenodo/ of one note."""
    found = files_below(folder)
    yield from extra(found, listed, "Zenodo record")
    for name in sorted(listed):
        if name not in found:
            yield f"missing file: {name}"
        elif found[name].is_symlink():
            yield f"a link and not a file: {name}"
        else:
            content = found[name].read_bytes()
            md5 = hashlib.md5(content).hexdigest()
            if (len(content), md5) != (listed[name]["size"], listed[name]["md5"]):
                yield f"different file: {name} has {len(content)} bytes and MD5 {md5}, " \
                      f"Zenodo gives {listed[name]['size']} bytes and MD5 {listed[name]['md5']}"


def contents_of_zips(paths):
    """The files in some zip files as {name: bytes}, without junk."""
    contents = {}
    for path in paths:
        with zipfile.ZipFile(path) as archive:
            for item in archive.infolist():
                if not item.is_dir() and not is_junk(item.filename):
                    contents[item.filename] = archive.read(item)
    return contents


def check_unpacked_folder(folder, zips):
    """Problems of the folder unpacked/ of one note."""
    if not zips:
        if folder.exists():
            yield "the folder unpacked/ exists, but the record contains no zip file"
        return
    if not folder.is_dir():
        yield "the folder unpacked/ is missing, but the record contains a zip file"
        return
    try:
        packed = contents_of_zips(zips)
    except (OSError, zipfile.BadZipFile) as error:
        yield f"the zip file cannot be read: {error}"
        return
    # If the zip file has one folder that contains everything, this folder may be left out.
    top = {name.split("/")[0] + "/" for name in packed}
    if len(top) == 1 and all("/" in name for name in packed) and not (folder / min(top)).is_dir():
        packed = {name[len(min(top)):]: content for name, content in packed.items()}
    found = files_below(folder)
    yield from extra(found, packed, "zip file (folder unpacked)")
    for name in sorted(packed):
        if name not in found:
            yield f"missing file: unpacked/{name}"
        elif found[name].is_symlink() or found[name].read_bytes() != packed[name]:
            yield f"different from the zip file: unpacked/{name}"


def check_folders(notes):
    """Compare all folders with the list.  Returns the number of problems."""
    problems = 0
    on_disk = {path.name for path in NOTES.iterdir() if path.is_dir()} if NOTES.is_dir() else set()
    for name in sorted(on_disk - set(notes) - JUNK):
        print(f"PROBLEM  notes/{name}: this folder is not in tools/zenodo_files.json (add it with --add)")
        problems += 1
    for name, entry in sorted(notes.items()):
        folder = NOTES / name
        zips = [folder / "zenodo" / file for file in entry["files"] if file.lower().endswith(".zip")]
        found = list(check_zenodo_folder(folder / "zenodo", entry["files"]))
        found += check_unpacked_folder(folder / "unpacked", zips)
        for problem in found:
            print(f"PROBLEM  notes/{name}: {problem}")
        problems += len(found)
        if any(problem.startswith("extra") for problem in found):
            print("NOTE     A program that you ran there may have written the extra files. Then delete them and check again.")
        if not found:
            unpacked = f", {len(files_below(folder / 'unpacked'))} unpacked files" if zips else ""
            print(f"ok       notes/{name}: {len(entry['files'])} files of Zenodo record {entry['record']}, "
                  f"version {entry['version']}{unpacked}")
    return problems


def check_live(notes):
    """Compare the list with the answers of Zenodo.  Returns the number of problems."""
    problems = 0
    for name, entry in sorted(notes.items()):
        answer = ask_zenodo(entry["record"])
        if answer is None:
            print(f"PROBLEM  Zenodo: there is no record {entry['record']} ({name})")
            problems += 1
            continue
        now = entry_of(answer)
        changed = [key for key in now if now[key] != entry.get(key)]
        if changed:
            print(f"PROBLEM  Zenodo: record {entry['record']} ({name}) differs from the list in: {', '.join(changed)}")
            problems += 1
        else:
            print(f"ok       Zenodo: record {entry['record']} ({name}) agrees with the list")
        if not all(version["is_last"] for version in answer["metadata"]["relations"]["version"]):
            print(f"NOTE     Zenodo: there is a newer version than record {entry['record']} ({name})")
        time.sleep(1)   # be kind to the server
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--live", action="store_true", help="also compare the list with the public Zenodo API")
    parser.add_argument("--add", nargs="+", metavar="NAME=ID", help="add notes to the list or update them, then stop")
    parser.add_argument("--from", dest="folder", metavar="FOLDER", help="with --add: read saved answers of Zenodo")
    options = parser.parse_args()
    if options.folder and not options.add:
        parser.error("--from is only used together with --add")
    try:
        if options.add:
            add_to_list(options.add, options.folder)
            return 0
        notes = read_list()
        if not notes:
            raise CannotCheck("tools/zenodo_files.json is missing or empty")
        problems = check_folders(notes)
        if options.live:
            problems += check_live(notes)
    except (CannotCheck, OSError, ValueError, KeyError) as error:
        print(f"CANNOT CHECK: {type(error).__name__}: {error}")
        return 2
    files = sum(len(entry["files"]) for entry in notes.values())
    print(f"FAIL: {problems} problem(s)" if problems else f"PASS: {len(notes)} notes, {files} published files, no difference")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

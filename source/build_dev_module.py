"""Differential build for the decompiled Europa 1200 sources (run with Python 3).

The decompiled sources do not round-trip perfectly, so a full build silently
corrupts records nobody edited. This tool compiles the pristine decompiled
sources and the working tree separately, then takes the original mod files and
replaces only the records whose compiled form changed between both builds.

    py -3 source/build_dev_module.py                 # build and report
    py -3 source/build_dev_module.py --install DIR   # also copy into a module

Rules for new content: append scripts, quests, menus, triggers and dialogs at
the end of their lists. Inserting in the middle renumbers existing records, and
the build refuses it. Added dialogs are then moved next to the lines of their
state: NPC lines go before the existing ones, player lines before the last one.
Append new global variables at the end of source/new_globals.txt and never
remove or reorder its lines: saved games would read the wrong values.
"""
import argparse
import re
import shutil
import subprocess
import sys
import tarfile
import io
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ORIGINAL = ROOT / "backup" / "Europe 1200 - original"
BASELINE_COMMIT = "61357c1"
SEEDS = ["variables.txt", "quick_strings.txt", "tag_uses.txt", "variable_uses.txt"]
STEPS = ["quests", "party_tmps", "scripts", "mission_tmps", "game_menus",
         "presentations", "simple_triggers", "dialogs"]
HEADER_STEPS = ["quests", "scripts", "game_menus", "presentations"]
# The decompiler shifted these operation names; the working tree has them fixed.
MISNAMED = {
    "position_is_behind_position": "get_sq_distance_between_positions_in_meters",
    "position_transform_position_to_parent": "get_sq_distance_between_position_heights",
    "position_transform_position_to_local": "position_transform_position_to_parent",
}
# Animation names the decompiler lost, by record: (file, record, animation).
LOST_ANIMATIONS = [("module_mission_templates.py", '("lead_charge"', "anim_strike_chest_front")]
# file -> regex matching the first line of a record (None: one record per line)
FILES = {
    "quests.txt": None,
    "party_templates.txt": None,
    "scripts.txt": re.compile(r"^\S+ -?[\d.]+ *$"),
    "mission_templates.txt": re.compile(r"^mst_"),
    "menus.txt": re.compile(r"^menu_"),
    "presentations.txt": re.compile(r"^prsnt_"),
    "simple_triggers.txt": None,
    "conversation.txt": None,
}
ENC = "latin-1"
PLAYER_LINE = 0x00010000
CACHE = ROOT / "test_build" / "baseline"


def read(path):
    return path.read_bytes().decode(ENC).replace("\r\n", "\n")


def write_stage(stage, name, text):
    # Keep the line endings of the original file.
    if b"\r\n" in (ORIGINAL / name).read_bytes():
        text = text.replace("\n", "\r\n")
    (stage / name).write_bytes(text.encode(ENC))


def split_records(name, text):
    lines = text.split("\n")
    head, body, start = lines[:2], lines[2:], FILES[name]
    while body and not body[-1].strip():
        body.pop()
    if start is None:
        return head, [[line] for line in body if line.strip()]
    records = []
    for line in body:
        if start.match(line):
            records.append([line])
        else:
            records[-1].append(line)
    return head, records


def tokens(record):
    return " ".join(record).split()


def declare_new_variables(seeds, source):
    # The process_*.py scripts never declare globals, so list the new ones here.
    # Saved games store globals by position: new_globals.txt fixes the order.
    ledger = source / "new_globals.txt"
    new = read(ledger).split() if ledger.exists() else []
    known = set(seeds["variables.txt"].decode(ENC).split()) | set(new)
    missing = []
    for path in sorted(source.glob("module_*.py")):
        for name in re.findall(r'\(assign, "\$(\w+)"', read(path)):
            if name not in known:
                known.add(name)
                missing.append(name)
    if ledger.exists() and missing:
        sys.exit("Append these globals at the end of source/new_globals.txt: " + " ".join(missing))
    new += missing
    for seed, lines in (("variables.txt", new), ("variable_uses.txt", ["0"] * len(new))):
        text = seeds[seed].decode(ENC).rstrip("\n") + "\n"
        seeds[seed] = (text + "".join(line + "\n" for line in lines)).encode(ENC)


def fix_decompiled_names(source):
    for path in source.glob("module_*.py"):
        text = re.sub(r"\b(%s)\b" % "|".join(MISNAMED), lambda m: MISNAMED[m.group(1)], read(path))
        path.write_bytes(text.encode(ENC))
    for name, record, animation in LOST_ANIMATIONS:
        text = read(source / name)
        start = text.index(record)
        fixed = text[start:].replace('"anim_"', '"%s"' % animation, 1)
        (source / name).write_bytes((text[:start] + fixed).encode(ENC))


def compile_tree(tree):
    src, out = tree / "source", tree / "test_build"
    log = ""
    seeds = {seed: read(ORIGINAL / seed).encode(ENC) for seed in SEEDS}
    declare_new_variables(seeds, src)
    # The first pass writes the ID_*.py headers used by the second one.
    for steps in (HEADER_STEPS, STEPS):
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir()
        for seed in SEEDS:
            (out / seed).write_bytes(seeds[seed])
        log = ""
        for step in steps:
            run = subprocess.run(["py", "-2.7", "-B", "process_%s.py" % step], cwd=src,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            text = run.stdout.decode(ENC)
            if run.returncode:
                sys.exit("process_%s failed:\n%s" % (step, text[-3000:]))
            log += text
    return out, log


def problems(log):
    return [l.strip() for l in log.splitlines() if re.search(r"error|warning", l, re.I)]


def place_dialogs(records, old_count):
    placed = list(records[:old_count])
    state = lambda rec: rec[0].split()[2]
    first, last = {}, {}
    for i, rec in enumerate(placed):
        first.setdefault(state(rec), i)
        last[state(rec)] = i
    before, tail = {}, []
    for rec in records[old_count:]:
        player = int(rec[0].split()[1]) & PLAYER_LINE
        spot = (last if player else first).get(state(rec))
        if spot is None:
            tail.append(rec)
        else:
            before.setdefault(spot, []).append(rec)
    return [r for i, rec in enumerate(placed) for r in before.get(i, []) + [rec]] + tail


def cached_baseline(tree):
    done = CACHE / "log.txt"
    if not done.exists():
        out, log = compile_tree(tree)
        shutil.rmtree(CACHE, ignore_errors=True)
        shutil.copytree(out, CACHE)
        done.write_text(log, encoding=ENC)
    return CACHE, done.read_text(encoding=ENC)


def merge(name, base_out, work_out, report):
    head, orig = split_records(name, read(ORIGINAL / name))
    _, base = split_records(name, read(base_out / name))
    _, work = split_records(name, read(work_out / name))
    if len(orig) != len(base) or len(work) < len(base):
        sys.exit("%s: record count %d/%d/%d" % (name, len(orig), len(base), len(work)))
    result = []
    for i, new in enumerate(work):
        label = tokens(new)[0] if name != "simple_triggers.txt" else "#%d" % i
        if i >= len(base):
            result.append(new)
            report.append("%s: added %s" % (name, label))
            continue
        o, b, n = tokens(orig[i]), tokens(base[i]), tokens(new)
        if name != "simple_triggers.txt" and b[0] != n[0]:
            sys.exit("%s: record %d renamed %s -> %s; append new records at the end"
                     % (name, i, b[0], n[0]))
        if n == b or n == o:
            result.append(orig[i])
        elif b != o:
            sys.exit("%s: %s was edited but does not round-trip; fix its decompiled source first"
                     % (name, label))
        else:
            result.append(new)
            report.append("%s: changed %s" % (name, label))
    if name == "conversation.txt":
        result = place_dialogs(result, len(orig))
    text = read(ORIGINAL / name)
    if result == orig:
        return text
    head[1] = re.sub(r"\d+", str(len(result)), head[1], count=1)
    return "\n".join(head + [l for r in result for l in r]) + "\n"


def merge_translations(stage, report):
    for extra in sorted((ROOT / "source" / "lang").glob("*/*.csv")):
        rel = Path("languages") / extra.parent.name / extra.name
        raw = (ORIGINAL / rel).read_bytes()
        bom, text = raw.startswith(b"\xef\xbb\xbf"), raw.decode("utf-8-sig")
        eol = "\r\n" if "\r\n" in text else "\n"
        new = dict(l.split("|", 1) for l in extra.read_text(encoding="utf-8").splitlines() if "|" in l)
        kept = [l for l in text.splitlines() if l.split("|", 1)[0] not in new]
        body = eol.join(kept + ["%s|%s" % kv for kv in new.items()]) + eol
        (stage / rel).parent.mkdir(parents=True, exist_ok=True)
        (stage / rel).write_bytes((b"\xef\xbb\xbf" if bom else b"") + body.encode("utf-8"))
        report.append("%s: %d translations" % (rel.as_posix(), len(new)))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--install", type=Path, help="module folder that receives the files")
    parser.add_argument("--out", type=Path, default=ROOT / "test_build" / "dev", help="staging folder")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        base, work = Path(tmp) / "base", Path(tmp) / "work"
        archive = subprocess.run(["git", "archive", BASELINE_COMMIT, "source"], cwd=ROOT,
                                 check=True, stdout=subprocess.PIPE).stdout
        tarfile.open(fileobj=io.BytesIO(archive)).extractall(base, filter="data")
        fix_decompiled_names(base / "source")
        shutil.copytree(ROOT / "source", work / "source", ignore=shutil.ignore_patterns("*.pyc", "lang"))
        with ThreadPoolExecutor(2) as pool:
            (base_out, base_log), (work_out, work_log) = pool.map(
                lambda job: job[0](job[1]), [(cached_baseline, base), (compile_tree, work)])
        known = set(problems(base_log))
        fresh = [p for p in problems(work_log) if p not in known]
        if fresh:
            sys.exit("New compiler problems:\n" + "\n".join(fresh))
        report, stage = [], args.out
        shutil.rmtree(stage, ignore_errors=True)
        stage.mkdir(parents=True)
        for name in FILES:
            write_stage(stage, name, merge(name, base_out, work_out, report))
        for name in ("variables.txt", "quick_strings.txt", "dialog_states.txt"):
            old, new = read(ORIGINAL / name).split("\n"), read(work_out / name).split("\n") \
                if (work_out / name).exists() else None
            skip = 1 if name == "quick_strings.txt" else 0
            old_body = [l.strip() for l in old[skip:] if l.strip()]
            new_body = [l.strip() for l in new[skip:] if l.strip()]
            if new_body[:len(old_body)] != old_body:
                sys.exit("%s: existing entries moved" % name)
            if any(l.startswith("$") for l in new_body[len(old_body):]):
                sys.exit("%s: undeclared global variable" % name)
            if len(new_body) > len(old_body):
                write_stage(stage, name, "\n".join(new))
                report.append("%s: %d added" % (name, len(new_body) - len(old_body)))
        merge_translations(stage, report)
    print("\n".join(report))
    if args.install:
        if not (args.install / "module.ini").exists():
            sys.exit("Not a module folder: %s" % args.install)
        shutil.copytree(stage, args.install, dirs_exist_ok=True)
        print("Installed into %s" % args.install)


if __name__ == "__main__":
    main()

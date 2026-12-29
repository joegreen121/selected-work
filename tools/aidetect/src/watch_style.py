"""Unprompted style learning: notice what Joseph edited, and update the rules.

This is meant to run without being asked: on a session start hook, or from the
command line. It is incremental and quiet. Each run

  1. looks at the folders he works in and finds documents saved since last time,
  2. diffs each against the previous save of the same document, and the Claude
     drafts against the live thesis,
  3. keeps the edits that moved a sentence away from AI style,
  4. appends them to data/style_pairs.jsonl (never re-reading old work), and
  5. rewrites data/joseph_style.json and docs/STYLE_RULES.md from the whole set.

Usage
  python watch_style.py            scan and report in one line
  python watch_style.py --quiet    say nothing unless something changed
  python watch_style.py --full     ignore the state file and rescan everything
  python watch_style.py --status   print what it knows, change nothing

Reads only. No document is ever modified, and nothing leaves the machine.
"""
import glob
import hashlib
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import style_learn as SL

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")
STATE = os.path.join(DATA, "watch_state.json")
PAIRS = os.path.join(DATA, "style_pairs.jsonl")
LOCK = os.path.join(DATA, "watch.lock")
LOG = os.path.join(DATA, "watch_log.txt")

MAX_FILE_MB = 60
MAX_NEW_FILES = 12          # keep one run short enough for a session hook


def load_state():
    if os.path.exists(STATE):
        try:
            with open(STATE, encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:                                   # noqa: BLE001
            pass
    return {"files": {}, "last_run": None, "runs": 0}


def save_state(state):
    os.makedirs(DATA, exist_ok=True)
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=1)
    os.replace(tmp, STATE)


def stamp(path):
    st = os.stat(path)
    return [int(st.st_mtime), st.st_size]


def candidate_files(dirs):
    out = []
    for d in dirs:
        for f in glob.glob(os.path.join(d, "*.docx")):
            name = os.path.basename(f)
            if name.startswith("~$"):
                continue
            try:
                if os.path.getsize(f) > MAX_FILE_MB * 1024 * 1024:
                    continue
            except OSError:
                continue
            out.append(f)
    return sorted(out)


def pair_key(p):
    h = hashlib.sha1()
    h.update((p["before"] + "||" + p["after"]).encode("utf-8", "replace"))
    return h.hexdigest()[:16]


def load_pairs():
    pairs, keys = [], set()
    if not os.path.exists(PAIRS):
        return pairs, keys
    with open(PAIRS, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                p = json.loads(line)
            except Exception:                               # noqa: BLE001
                continue
            pairs.append(p)
            keys.add(p.get("key") or pair_key(p))
    return pairs, keys


def append_pairs(new):
    os.makedirs(DATA, exist_ok=True)
    with open(PAIRS, "a", encoding="utf-8") as fh:
        for p in new:
            fh.write(json.dumps(p, ensure_ascii=False) + "\n")


def note(msg):
    os.makedirs(DATA, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write("{}  {}\n".format(time.strftime("%Y-%m-%d %H:%M"), msg))


def main():
    args = sys.argv[1:]
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    quiet = "--quiet" in args
    full = "--full" in args
    dirs = SL.DEFAULT_DIRS
    if "--dirs" in args:
        i = args.index("--dirs") + 1
        dirs = [a for a in args[i:] if not a.startswith("--")]

    state = load_state()
    pairs, keys = load_pairs()

    if "--status" in args:
        print("watcher state: {} runs, last {}, {} documents tracked, "
              "{} edit pairs learned".format(
                  state.get("runs", 0), state.get("last_run") or "never",
                  len(state.get("files", {})), len(pairs)))
        return 0

    # one run at a time: a session hook can fire twice in quick succession
    if os.path.exists(LOCK):
        try:
            if time.time() - os.path.getmtime(LOCK) < 600:
                if not quiet:
                    print("another scan is running")
                return 0
        except OSError:
            pass
    os.makedirs(DATA, exist_ok=True)
    with open(LOCK, "w", encoding="utf-8") as fh:
        fh.write(str(os.getpid()))

    try:
        files = candidate_files(dirs)
        known = {} if full else dict(state.get("files", {}))
        changed = [f for f in files if known.get(f) != stamp(f)]
        first_run = not known

        new_pairs = []
        looked_at = 0
        if first_run and not full:
            # Nothing learned yet: do the full sweep once, the same way
            # style_learn does, so there is something to work with.
            for _key, chain in SL.version_chains(dirs):
                for a, b in zip(chain, chain[1:]):
                    found = SL.changed_sentences(SL.load_doc(a), SL.load_doc(b))
                    for p in found:
                        p["origin"] = "{} -> {}".format(os.path.basename(a),
                                                        os.path.basename(b))
                    new_pairs.extend(found)
            looked_at = len(files)
        else:
            by_base = {}
            for f in files:
                by_base.setdefault(SL.base_key(f), []).append(f)
            for f in changed[:MAX_NEW_FILES]:
                siblings = sorted(by_base.get(SL.base_key(f), []),
                                  key=lambda p: os.path.getmtime(p))
                if len(siblings) < 2:
                    continue
                idx = siblings.index(f)
                prev = siblings[idx - 1] if idx > 0 else None
                if prev is None:
                    continue
                found = SL.changed_sentences(SL.load_doc(prev), SL.load_doc(f))
                for p in found:
                    p["origin"] = "{} -> {}".format(os.path.basename(prev),
                                                    os.path.basename(f))
                new_pairs.extend(found)
                looked_at += 1

        # drafts Claude wrote, next to what reached the live thesis
        thesis = SL.LIVE_THESIS
        thesis_changed = full or first_run or (
            os.path.exists(thesis) and known.get(thesis) != stamp(thesis))
        if thesis_changed:
            new_pairs.extend(SL.draft_to_final_pairs(
                os.path.join(ROOT, "corpus", "ai", "claude_docs"), thesis))

        # keep only pairs never seen before
        fresh = []
        for p in new_pairs:
            k = pair_key(p)
            if k in keys:
                continue
            keys.add(k)
            p["key"] = k
            p["seen"] = time.strftime("%Y-%m-%d %H:%M")
            fresh.append(p)

        if fresh:
            append_pairs(fresh)
            pairs.extend(fresh)

        # rebuild the rules from everything learned so far
        rebuilt = False
        # --full means "rebuild from everything", so it rebuilds even when the
        # sweep turns up no edit the file has not already seen.
        if fresh or full or not os.path.exists(os.path.join(DATA, "joseph_style.json")):
            with open(os.path.join(DATA, "model.json"), encoding="utf-8") as fh:
                model = json.load(fh)
            rules = SL.mine(pairs, model, quiet=True)
            profile = model.get("human_profile", {})
            lex = SL.his_lexicon(model)
            out = {"built": time.strftime("%Y-%m-%d %H:%M"), "dirs": dirs,
                   "profile": profile, "lexicon": lex, "rules": rules,
                   "learned_from_pairs": len(pairs)}
            with open(os.path.join(DATA, "joseph_style.json"), "w",
                      encoding="utf-8") as fh:
                json.dump(out, fh, indent=1)
            os.makedirs(DOCS, exist_ok=True)
            SL.write_markdown(rules, profile, lex,
                              os.path.join(DOCS, "STYLE_RULES.md"))
            rebuilt = True

        state["files"] = {f: stamp(f) for f in files}
        state["last_run"] = time.strftime("%Y-%m-%d %H:%M")
        state["runs"] = state.get("runs", 0) + 1
        save_state(state)

        msg = ("{} documents changed, {} examined, {} new edits learned, "
               "{} edits in total{}".format(
                   len(changed), looked_at, len(fresh), len(pairs),
                   ", rules rebuilt" if rebuilt else ""))
        if fresh or not quiet:
            note(msg)
        if not quiet or fresh:
            print("style watcher: " + msg)
        return 0
    finally:
        try:
            os.remove(LOCK)
        except OSError:
            pass


if __name__ == "__main__":
    sys.exit(main())

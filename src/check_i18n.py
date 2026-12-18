#!/usr/bin/env python3
"""Compare the translated content files with the English ones, line by line.

    python3 src/check_i18n.py ar                        # every file of one language
    python3 src/check_i18n.py tr industries contact     # only the files whose path starts with one of these

Every line must keep its marker, its inline marks, its numbers and its addresses (rules: src/i18n/GLOSSARY.md), and
names of practice areas, industries and fixed headings must be the glossary's. Exits with 1 if anything differs.
"""
import json
import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
MARK = re.compile(r"^(# |~ |## |### |- |-> )?")
COUNTED = ("**", " \\\\ ", " | ", "→", "[", "]")
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")


def glossary(lang):
    """English -> translation for the two tables of fixed names (headings and labels; practice areas and industries)."""
    col = {"ar": 1, "tr": 2}[lang]
    fixed, on = {}, False
    for line in (SRC / "i18n" / "GLOSSARY.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            on = line.startswith(("## Fixed headings", "## Practice areas"))
        elif on and line.startswith("| ") and not line.startswith(("| English", "|---")):
            cells = [c.strip() for c in line.strip("|").split(" | ")]
            cells = [c.strip(" |") for c in cells]
            if len(cells) == 3 and " / " not in cells[0]:
                fixed[cells[0]] = cells[col]
    return fixed


def numbers(text, lang):
    found = [n.rstrip(".,") for n in NUMBER.findall(text)]
    return sorted(re.sub(r"[.,]", "", n) for n in found)


def compare(rel, lang, fixed):
    en = (SRC / "content" / rel).read_text(encoding="utf-8").splitlines()
    path = SRC / "i18n" / lang / "content" / rel
    if not path.exists():
        return [f"{rel}: missing"]
    tr = path.read_text(encoding="utf-8-sig").splitlines()
    out = []
    if len(en) != len(tr):
        out.append(f"{rel}: {len(tr)} lines, English has {len(en)}")
    for i, (a, b) in enumerate(zip(en, tr), 1):
        def bad(what):
            out.append(f"{rel}:{i}: {what}\n    EN {a[:150]}\n    {lang.upper()} {b[:150]}")
        if bool(a.strip()) != bool(b.strip()):
            bad("blank line on one side only")
            continue
        ma, mb = MARK.match(a)[0], MARK.match(b)[0]
        if ma != mb:
            bad(f"marker {mb!r}, expected {ma!r}")
            continue
        for mark in COUNTED:
            if a.count(mark) != b.count(mark):
                bad(f"{mark!r} {b.count(mark)} times, expected {a.count(mark)}")
        ita = lambda s: len(re.findall(r"(?<!\*)\*(?!\*)", s))
        if ita(a) != ita(b):
            bad("italic marks differ")
        if re.match(r"- \*\*.+?\*\* — ", a) and not re.match(r"- \*\*.+?\*\* — ", b):
            bad("list item must read '- **Name** — description'")
        if re.findall(r"[\w.+-]+@[\w.-]+\w", a) != re.findall(r"[\w.+-]+@[\w.-]+\w", b):
            bad("email addresses differ")
        na, nb = numbers(a, lang), numbers(b, lang)
        if na != nb and not a.startswith("["):
            bad(f"numbers {nb}, expected {na}")
        if lang == "ar" and re.search(r"[٠-٩]", b):
            bad("use Western digits")
        bare = a[len(ma):].replace(" →", "").strip()
        if bare in fixed and b[len(mb):].replace(" →", "").strip() != fixed[bare]:
            bad(f"glossary: {fixed[bare]}")
        for name in ("Privacy Policy", "Cookie Policy", "Contact page", "Cookie Settings"):
            if name in a and fixed[name] not in b:
                bad(f"must contain: {fixed[name]}")
        if a == b and not a.endswith(" Baba") and re.search(r"[a-z]{4}", re.sub(r"\S+@\S+", "", a)):
            bad("not translated")
    return out


def seo(lang):
    en = json.loads((SRC / "seo.json").read_text(encoding="utf-8"))
    path = SRC / "i18n" / lang / "seo.json"
    if not path.exists():
        return ["seo.json: missing"]
    tr = json.loads(path.read_text(encoding="utf-8-sig"))
    out = [f"seo.json: {k} missing" for k in en if k not in tr]
    out += [f"seo.json: {k} not in the English file" for k in tr if k not in en]
    for k in en.keys() & tr.keys():
        for f in ("title", "description"):
            if not tr[k].get(f) or tr[k][f] == en[k][f]:
                out.append(f"seo.json: {k} {f} empty or not translated")
    return out


def check(lang, only=()):
    fixed = glossary(lang)
    files = sorted(p.relative_to(SRC / "content").as_posix() for p in (SRC / "content").rglob("*.txt"))
    problems, n = [], 0
    for rel in files:
        if only and not rel.startswith(tuple(only)):
            continue
        n += 1
        problems += compare(rel, lang, fixed)
    if not only or "seo" in only:
        problems += seo(lang)
    return n, problems


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2 or sys.argv[1] not in ("ar", "tr"):
        sys.exit(__doc__)
    count, found = check(sys.argv[1], [a.replace("\\", "/") for a in sys.argv[2:]])
    print("\n".join(found))
    print(f"{sys.argv[1]}: {count} files checked, {len(found)} problems")
    sys.exit(1 if found else 0)

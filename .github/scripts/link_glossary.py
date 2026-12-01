#!/usr/bin/env python3
"""Link the first mention of each glossary term on a page to its glossary note.

Runs in CI on the build checkout, before Quartz, so the published site gets
the links while the notes in the repository stay unchanged:

    python3 .github/scripts/link_glossary.py [--dry-run] [vault-root]

A term is matched by its file name and its frontmatter aliases. Only the first
mention per page is linked; frontmatter, headings, code, existing links,
images, HTML and the term's own page are left alone.
"""
import argparse
import glob
import json
import os
import re
import sys

# Aliases too generic or too code-like to link from prose.
SKIP_ALIASES = {"oneshot", "offline mode", "quote crate"}
# Characters that mark an alias as code rather than prose (e.g. "&T", "Box<T>").
CODE_CHARS = set("<>[]&?`:!{}*")


def frontmatter(text):
    """Return ({"aliases": [...]}, end offset). Reads only the aliases list,
    so the script needs nothing beyond the Python standard library."""
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, 0
    aliases, in_aliases = [], False
    for line in m.group(1).split("\n"):
        if re.match(r"^aliases:\s*(\[\s*\])?\s*$", line):
            in_aliases = True
            continue
        if in_aliases:
            item = re.match(r"^\s+-\s+(.*)$", line)
            if not item:
                break
            value = item.group(1).strip()
            if value.startswith('"'):
                value = json.loads(value)
            elif value.startswith("'"):
                value = value[1:-1].replace("''", "'")
            aliases.append(value)
    return {"aliases": aliases}, m.end()


def load_terms(root):
    """Return {alias: term} and the compiled matcher."""
    by_alias, clashes = {}, set()
    for path in glob.glob(os.path.join(root, "glossary", "*.md")):
        term = os.path.splitext(os.path.basename(path))[0]
        fm, _ = frontmatter(open(path, encoding="utf-8").read())
        names = [term] + [str(a) for a in (fm.get("aliases") or [])]
        for name in names:
            name = name.strip()
            if (len(name) < 3 or name.lower() in SKIP_ALIASES
                    or CODE_CHARS & set(name) or not name[0].isalnum()):
                continue
            # Acronyms, CamelCase names (an uppercase letter inside a word,
            # as in "WebAssembly" or "SQLx") and short words match
            # case-sensitively; ordinary phrases match in any case.
            exact = len(name) <= 5 or re.search(r"\w[A-Z]", name) is not None
            key = name if exact else name.lower()
            if key in by_alias and by_alias[key][0] != term:
                clashes.add(key)
            by_alias[key] = (term, exact)
    for key in clashes:
        del by_alias[key]
    # Longest first, so "Cargo workspaces" wins over "Cargo".
    alternatives = sorted(by_alias, key=len, reverse=True)
    pattern = re.compile(
        r"(?<![\w\-/.#])(" + "|".join(re.escape(a) for a in alternatives) + r")(?![\w\-])",
        re.IGNORECASE,
    )
    return by_alias, pattern


# Spans in a line that must not be touched.
PROTECTED = re.compile(
    r"`[^`]*`"                      # inline code
    r"|!?\[\[[^\]]*\]\]"            # wiki links and embeds
    r"|!?\[[^\]]*\]\([^)]*\)"       # markdown links and images
    r"|<[^>]+>"                     # HTML tags
    r"|https?://\S+"                # bare URLs
    r"|\$[^$]+\$"                   # inline math
)


def link_page(text, own_term, by_alias, pattern):
    fm_end = frontmatter(text)[1]
    head, body = text[:fm_end], text[fm_end:]
    linked = {own_term} if own_term else set()
    out, fence, count = [], None, 0

    for line in body.split("\n"):
        stripped = line.lstrip()
        m = re.match(r"(```+|~~~+)", stripped)
        if m:
            tok = m.group(1)[:3]
            fence = None if fence == tok else (fence or tok)
            out.append(line)
            continue
        if fence or stripped.startswith("#") or stripped.startswith(">") and stripped[1:].lstrip().startswith("[!"):
            out.append(line)
            continue
        in_table = stripped.startswith("|")

        def link_text(segment):
            nonlocal count

            def sub(match):
                nonlocal count
                found = match.group(1)
                entry = by_alias.get(found) or by_alias.get(found.lower())
                if not entry:
                    return found
                term, exact = entry
                if exact and found not in by_alias:
                    return found
                if term in linked:
                    return found
                linked.add(term)
                count += 1
                sep = "\\|" if in_table else "|"
                return f"[[{term}{sep}{found}]]"

            return pattern.sub(sub, segment)

        pieces, last = [], 0
        for pm in PROTECTED.finditer(line):
            pieces.append(link_text(line[last:pm.start()]))
            pieces.append(pm.group(0))
            last = pm.end()
        pieces.append(link_text(line[last:]))
        out.append("".join(pieces))

    return head + "\n".join(out), count


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--dry-run", action="store_true", help="report counts without writing")
    args = ap.parse_args()

    by_alias, pattern = load_terms(args.root)
    pages = [p for p in glob.glob(os.path.join(args.root, "**", "*.md"), recursive=True)
             if not os.path.relpath(p, args.root).startswith(("templates", ".", "quartz"))]
    total = 0
    for path in sorted(pages):
        rel = os.path.relpath(path, args.root)
        own = os.path.splitext(os.path.basename(path))[0] if rel.startswith("glossary" + os.sep) else None
        text = open(path, encoding="utf-8").read()
        new, n = link_page(text, own, by_alias, pattern)
        total += n
        if n and not args.dry_run:
            open(path, "w", encoding="utf-8").write(new)
        if n:
            print(f"{n:4d}  {rel}")
    print(f"{total} glossary links in {len(pages)} pages", file=sys.stderr)


if __name__ == "__main__":
    main()

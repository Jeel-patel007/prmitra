import re

def annotate(diff: str):
    """Number the new-file lines; return (text, {(path, line)} that were added)."""
    out, added, path, line, in_hunk = [], set(), None, 0, False
    for raw in diff.splitlines():
        if raw.startswith("diff --git"):
            in_hunk, path = False, None
        elif not in_hunk and raw.startswith("+++ "):
            path = raw[6:] if raw.startswith("+++ b/") else None
            if path:
                out.append(f"FILE: {path}")
        elif m := re.match(r"@@ -\S+ \+(\d+)", raw):
            line, in_hunk = int(m[1]), True
        elif in_hunk and path and not raw.startswith("\\"):
            if raw.startswith("-"):
                out.append(f"     {raw}")
                continue
            if raw.startswith("+"):
                added.add((path, line))
            out.append(f"{line:4} {raw}")
            line += 1
    return "\n".join(out), added

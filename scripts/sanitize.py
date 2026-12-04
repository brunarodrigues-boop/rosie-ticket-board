"""Turn a full ticket-board export (data.js) into the public one: no student data.

    python3 scripts/sanitize.py <full data.js> data.js

Kept per ticket (allowlist; anything else is dropped): number, campus, status,
section, classification, owning team, dates, and the STAFF fields (owner,
assigned, closed by, escalated by, waiting on, routed to). Removed: the title
and the ticket link (both carry the student's name and email). The reporter is
kept only when that person also appears in a staff field; students report
tickets too, so any other reporter becomes "Reported in Rosie".
"""
import json, re, sys

TYPE = {"student-academic": "Student academic", "platform-bug": "Platform bug",
        "configuration": "Configuration", "question": "Question", "data": "Data",
        "content": "Content"}
KEEP = ["n", "c", "s", "bs", "ty", "tm", "d", "o", "al", "cb", "ca", "eb", "q", "sec", "w"]
STAFF_FIELDS = ["o", "al", "cb", "eb", "w"]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}")

def load(path):
    s = open(path, encoding="utf-8").read()
    d = json.loads(s[s.index("{"): s.index("};") + 1])
    m = re.search(r'window\.PULLED\s*=\s*"([^"]+)"', s)
    return d, (m.group(1) if m else d.get("boardAt"))

def sanitize(D):
    T = D["T"]
    staff = set(D.get("P", [])) | set(D.get("ENG", []))
    for t in T:
        staff |= {t.get(f) for f in STAFF_FIELDS if t.get(f)}
        if t.get("rc") and t["rc"].get("p"): staff.add(t["rc"]["p"])
    out = []
    for t in T:
        x = {k: t.get(k) for k in KEEP}
        x["t"] = f'{TYPE.get(t.get("ty"), "Ticket")} ticket'
        x["u"] = f'https://problems.beyondrosie.com/task/{int(t["n"])}'
        by = t.get("by") or ""
        x["by"] = by if (by in staff or by in ("", "detection")) else "Reported in Rosie"
        rc = t.get("rc")
        x["rc"] = ({"p": rc.get("p", ""), "why": rc.get("why", "")} if rc else None)
        out.append(x)
    pub = {"P": D.get("P", []), "T": out, "boardAt": D.get("boardAt"), "ENG": D.get("ENG", [])}
    blob = json.dumps(pub, ensure_ascii=False)
    assert not EMAIL.search(blob), "an email address survived sanitizing"
    return pub

if __name__ == "__main__":
    D, pulled = load(sys.argv[1])
    pub = sanitize(D)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write("window.D=" + json.dumps(pub, ensure_ascii=False) + ";\n")
        f.write(f'window.PULLED="{pulled}";\n')
    print(f"{len(pub['T'])} tickets written to {sys.argv[2]}")

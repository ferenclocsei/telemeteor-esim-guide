#!/usr/bin/env python3
"""Data / logic audit for the eSIM guide — a build-free, CI-friendly companion to
the in-browser tools/flow-audit.html. Run from the repo root:  python3 tools/data-audit.py

Checks (exits non-zero on any failure):
  1. 4-language string parity (ui / screen / steps key sets identical)
  2. Placeholder consistency ({date}, {code}, … match across languages)
  3. Catalog integrity (no duplicate models; every model-code alias resolves to
     its own model via the real search logic)
  4. Troubleshoot graph (no dangling refs, nothing unreachable, no dead-ends,
     every question has yes/no, every fix has solved/notsolved)
  5. Structure -> strings coverage (every title/body/warning/tapPoint key exists)
  6. SVG illustrations -> strings (every data-key referenced has a string)
"""
import json, re, sys, glob, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["hu", "en", "sr", "hr"]
SECTIONS = ["ui", "screen", "steps"]
fails = []
def fail(msg): fails.append(msg)

def load(path): return json.load(open(os.path.join(ROOT, path), encoding="utf-8"))

# ---- 1 & 2: strings parity + placeholders ----
strings = {l: load(f"content/strings/{l}.json") for l in LANGS}
base = {s: set(strings["hu"][s].keys()) for s in SECTIONS}
for l in LANGS[1:]:
    for s in SECTIONS:
        ks = set(strings[l][s].keys())
        missing, extra = base[s] - ks, ks - base[s]
        if missing: fail(f"[parity] {l}/{s} missing keys: {sorted(missing)[:8]}")
        if extra:   fail(f"[parity] {l}/{s} extra keys: {sorted(extra)[:8]}")
PH = re.compile(r"\{([a-zA-Z0-9_]+)\}")
for s in SECTIONS:
    for k in base[s]:
        sets = {}
        for l in LANGS:
            v = strings[l][s].get(k)
            if isinstance(v, str): sets[l] = set(PH.findall(v))
        if sets and any(sets[l] != sets["hu"] for l in sets):
            fail(f"[placeholder] {s}.{k}: {{ {dict((l, sorted(sets[l])) for l in sets)} }}")

# ---- 3: catalog integrity ----
cat = load("content/models/catalog.json")["models"]
seen = {}
for m in cat:
    key = (m["brand"], m["model"])
    if key in seen: fail(f"[catalog] duplicate model: {key}")
    seen[key] = m
def norm(x):
    x = str(x or "").lower().replace("plus", "+")
    return re.sub(r"[^a-z0-9+]", "", x)
def haystack(m):
    return [norm(p) for p in [m["brand"], m["model"], f"{m['brand']} {m['model']}"] + m.get("aliases", [])]
def search(q):
    nq = norm(q)
    if not nq: return []
    toks = [norm(t) for t in re.split(r"[^a-z0-9+]+", q.lower()) if norm(t)]
    scored = []
    for m in cat:
        hs = haystack(m); sc = 0
        if any(nq in h for h in hs): sc = 100 - min(60, len(hs[1]) - len(nq))
        elif toks and all(any(t in h for h in hs) for t in toks): sc = 40
        if sc > 0:
            if norm(f"{m['brand']} {m['model']}").startswith(nq): sc += 30
            scored.append((sc, m))
    scored.sort(key=lambda x: (-x[0], len(x[1]["model"])))
    return [m for _, m in scored]
coded = 0
for m in cat:
    aliases = m.get("aliases", [])
    if aliases: coded += 1
    for code in aliases:
        res = search(code)
        if not res:
            fail(f"[catalog] code '{code}' ({m['model']}) resolves to NO model")
        elif m not in res:
            fail(f"[catalog] code '{code}' does not return its own model {m['model']}")

# ---- 4: troubleshoot graph ----
ts = load("content/structure/troubleshoot.json")
nodes = {n["id"]: n for n in ts["nodes"]}
LINK = ["next", "yes", "no", "solved", "notsolved", "retry", "back"]
TERMINAL_TYPES = {"end-success", "end-support", "reassure"}
def outs(n):
    r = [(f, n[f]) for f in LINK if isinstance(n.get(f), str)]
    for o in n.get("options", []) or []:
        if isinstance(o, dict) and "next" in o: r.append(("option", o["next"]))
    return r
for nid, n in nodes.items():
    for f, t in outs(n):
        if t not in nodes: fail(f"[troubleshoot] dangling {nid}.{f} -> '{t}'")
    if n["type"] == "question" and not (n.get("yes") and n.get("no")):
        fail(f"[troubleshoot] question '{nid}' missing yes/no")
    if n["type"] == "fix" and not (n.get("solved") and n.get("notsolved")):
        fail(f"[troubleshoot] fix '{nid}' missing solved/notsolved")
    if not outs(n) and n.get("type") not in TERMINAL_TYPES:
        fail(f"[troubleshoot] dead-end non-terminal node '{nid}'")
seenn = set(); stack = [ts["start"]]
while stack:
    x = stack.pop()
    if x in seenn or x not in nodes: continue
    seenn.add(x); stack += [t for _, t in outs(nodes[x])]
for nid in nodes:
    if nid not in seenn: fail(f"[troubleshoot] unreachable node '{nid}'")

# ---- 5 & 6: structure -> strings + SVG data-keys -> strings ----
hu_steps, hu_screen = strings["hu"]["steps"], strings["hu"]["screen"]
def step_key_ok(k): return k in hu_steps
for sf in sorted(glob.glob(os.path.join(ROOT, "content/structure/*.json"))):
    d = json.load(open(sf, encoding="utf-8"))
    name = os.path.basename(sf)
    for st in d.get("steps", []):
        for kf in ("titleKey", "bodyKey", "warningKey"):
            k = st.get(kf)
            if k and not step_key_ok(k): fail(f"[structure] {name} {st.get('id')}.{kf}='{k}' not in steps strings")
        for tp in st.get("tapPoints", []) or []:
            k = tp.get("labelKey")
            if k and not step_key_ok(k): fail(f"[structure] {name} {st.get('id')} tapPoint labelKey '{k}' missing")
        ill = st.get("illustration")
        if ill:
            svgp = os.path.join(ROOT, "assets/illustrations", ill)
            if not os.path.exists(svgp):
                fail(f"[structure] {name} {st.get('id')} illustration missing: {ill}")
            else:
                for dk in re.findall(r'data-key="([^"]+)"', open(svgp, encoding="utf-8").read()):
                    if dk.startswith("screen."):
                        if dk[len("screen."):] not in hu_screen: fail(f"[svg] {ill} data-key '{dk}' missing in screen strings")
                    elif dk not in hu_steps and dk.replace("steps.", "") not in hu_steps:
                        fail(f"[svg] {ill} data-key '{dk}' missing in strings")

# ---- report ----
print(f"models: {len(cat)} | with codes: {coded} | ts nodes: {len(nodes)} | ui keys: {len(base['ui'])}")
if fails:
    print(f"\n✗ {len(fails)} problem(s):")
    for f in fails: print("  -", f)
    sys.exit(1)
print("✓ data-audit passed — parity, placeholders, catalog, troubleshoot graph, structure/SVG coverage all OK")

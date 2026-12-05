#!/usr/bin/env python3
"""Credits for the engines: author, licence and source of every firmware, from EFM Rack's metadata (engine_info.hpp,
Added-/Expansion-engine-sources.csv). Writes engines_src/ENGINES.md and engines_src/engines.json.
    python3 tools/credits.py <EFM Rack repo>"""
import csv, json, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from make_engines import display  # noqa: E402

def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower().replace("host audition", ""))

def main(efm):
    info = re.findall(r'\{"([^"]*)", "([^"]*)", "[^"]*", "[^"]*", "[^"]*", "[^"]*", "([^"]*)", "([^"]*)", "([^"]*)", "([^"]*)"\}',
                      open(os.path.join(efm, "src/engine_info.hpp")).read())
    meta = {}
    for key, author, ver, lic, url, dev in info:
        meta[norm(key)] = dict(author=author, version=ver, license=lic, source=url)
    for r in csv.DictReader(open(os.path.join(efm, "Expansion-engine-sources.csv"))):
        meta[norm(r["id"] + r["version"])] = dict(author=r["author"], version=r["version"], license=r["license"], source=r["source"])
    for r in csv.DictReader(open(os.path.join(efm, "Added-engine-sources.csv"))):
        k = norm(r["Package"][:-5])
        meta.setdefault(k, {}).update(dict(license=r["License listed in catalog"], source=r["Source for release"]))
        meta[k].setdefault("author", r["Author repository"].split("/")[0])
    alias = {"amb132rack": "amb1132", "grimm202": "grmm202", "fmkick051rack": "fmkick051", "fmkick051": "fmkick051", "polly064rack": "polly064",
             "fomni05": "omni05", "dungeontracker15": "dungeontracker15", "choralroot046clean": "choralroot046",
             "niagaradrift031": "niagara031", "zen112": "zen12", "fmini260": "fmini1260", "mutabledreams24": "mutabledreams24",
             "zen1": "zen12"}
    rows = []
    for f in sorted(os.listdir(os.path.join(efm, "res"))):
        if not f.endswith(".rfm1"):
            continue
        slug = f[:-5]
        k = norm(slug)
        k = alias.get(k, k)
        m = meta.get(k)
        if not m:
            for mk in meta:   # a looser match: same leading letters and version digits
                if mk.startswith(re.sub(r"\d.*", "", k)) and re.sub(r"\D", "", mk) == re.sub(r"\D", "", k):
                    m = meta[mk]; break
        r = dict(slug=slug, name=display(slug), **(m or {"author": "?", "license": "?", "source": "?"}))
        if slug.startswith("choralroot"):
            r["source"] = "https://github.com/Quixotic7/ChoralRootFM1"
            r["license"] = "GPL-3.0-only (cleaned build: the unlicensed Casio and Prophet factory banks are removed, as in EFM Rack)"
        rows.append(r)
    json.dump(rows, open(os.path.join(ROOT, "engines_src", "engines.json"), "w"), indent=1)
    md = ["# FM1EXXL engines", "",
          "Each engine file (`.fm1x`) is one FM-1 firmware, compiled from its author's open source (the host build EFM Rack makes "
          "with that firmware's host patch) and translated for the Force's ARM processor. Every firmware keeps its own licence and "
          "belongs to its author; the licence texts are in `LICENSES/`.", "",
          "| Engine | File | Author | Licence | Source |", "|---|---|---|---|---|"]
    for r in rows:
        md.append("| %s | %s.fm1x | %s | %s | %s |" % (r["name"], r["slug"], r.get("author", "?"), r.get("license", "?"), r.get("source", "?")))
    open(os.path.join(ROOT, "engines_src", "ENGINES.md"), "w").write("\n".join(md) + "\n")
    miss = [r["slug"] for r in rows if r.get("license", "?") == "?"]
    print("engines %d, without credits: %s" % (len(rows), miss or "none"))

if __name__ == "__main__":
    main(sys.argv[1])

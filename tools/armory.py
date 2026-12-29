#!/usr/bin/env python3
"""Fetch Ret Shockadin's public armory page and save the parts the planner uses to armory.json."""
import json, re, sys, time, urllib.request

URL = "https://worldofwarcraft.blizzard.com/en-gb/forever/eu/armory/character/ret-shockadin"
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (paladin-29-twink planner)", "Accept-Language": "en-GB"})
html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
key = "var characterProfileInitialState = "
i = html.index(key) + len(key)
state, _ = json.JSONDecoder().raw_decode(html[i:])
c = state["character"]

STAT = {"STAMINA": "sta", "STRENGTH": "str", "AGILITY": "agi", "INTELLECT": "int", "SPIRIT": "spi", "SPELL_POWER": "sp", "HEALING": "heal"}
gear = {}
for slot, g in (c.get("gear") or {}).items():
    st = {}
    if (g.get("armor") or {}).get("value"):
        st["arm"] = g["armor"]["value"]
    for x in g.get("stats") or []:
        t = (x.get("type") or {}).get("type", "")
        k = "arm" if t == "EXTRA_ARMOR" else "def" if "DEFENSE" in t else STAT.get(t)
        if k:
            st[k] = st.get(k, 0) + (x.get("value") or 0)
    for sp in g.get("spells") or []:
        m = re.search(r"Increased Defense \+(\d+)", sp.get("description") or "")
        if m:
            st["def"] = st.get("def", 0) + int(m.group(1))
    w = g.get("weapon") or {}
    gear[slot] = {"id": g.get("id"), "name": g.get("name"), "quality": (g.get("quality") or {}).get("type"), "st": st,
                  "dps": (w.get("dps") or {}).get("value"), "lv": ((g.get("requirements") or {}).get("level") or {}).get("value")}

profs = []
for p in (c.get("professions") or {}).get("primaries", []) + (c.get("professions") or {}).get("secondaries", []):
    t = (p.get("tiers") or [{}])[0]
    profs.append({"name": p.get("name"), "skill": t.get("skillPoints"), "max": t.get("maxSkillPoints")})

talents = {}
for s in c.get("specs") or []:
    for t in s.get("talents") or []:
        talents[t["name"]] = t.get("rank", 0)

out = {
    "fetched": int(time.time()),
    "updated": (c.get("lastUpdatedTimestamp") or {}).get("epoch"),
    "name": f'{c.get("name")} {c.get("surname") or ""}'.strip(),
    "level": c.get("level"),
    "gear": gear,
    "professions": profs,
    "talents": talents,
    "honorableKills": ((c.get("pvp") or {}).get("honorableKills") or {}).get("value"),
    "pvpRank": ((c.get("pvp") or {}).get("rank") or {}).get("value"),
}
with open(sys.argv[1] if len(sys.argv) > 1 else "armory.json", "w") as f:
    json.dump(out, f, indent=1)
print(out["name"], "level", out["level"], len(gear), "items")

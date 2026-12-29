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

gear = {}
for slot, g in (c.get("gear") or {}).items():
    gear[slot] = {"id": g.get("id"), "name": g.get("name"), "quality": (g.get("quality") or {}).get("type")}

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

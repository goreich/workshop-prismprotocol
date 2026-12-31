# -*- coding: utf-8 -*-
import os, re, glob
from pathlib import Path
G=Path(r"D:/STEAM/steamapps/common/Hearts of Iron IV")
V=Path(r"D:/STEAM/steamapps/workshop/content/394360/2993772482")
M=Path(r"C:/Users/zhaoc/Documents/Paradox Interactive/Hearts of Iron IV/mod/prism_protocol")
# known icon/gfx names from vanilla + vnr + mod
gfx=set()
for root in (G,V,M):
    for p in glob.glob(str(root / "**" / "*.gfx"), recursive=True):
        gfx |= set(re.findall(r'name\s*=\s*"([^"]+)"', Path(p).read_text(encoding="utf-8",errors="ignore"), re.I))
        gfx |= set(re.findall(r'name\s*=\s*([A-Za-z0-9_]+)', Path(p).read_text(encoding="utf-8",errors="ignore")))
    gfx |= set(x.stem for x in root.glob("gfx/**/*.*"))
# known loc keys
loc=set()
for root in (G,V,M):
    for p in glob.glob(str(root / "localisation" / "**" / "*.yml"), recursive=True):
        for l in Path(p).read_text(encoding="utf-8-sig",errors="ignore").splitlines():
            m=re.match(r'^\s*([A-Za-z0-9_\.]+):\d*\s*"',l)
            if m: loc.add(m.group(1))
# mod references
refs_icon=set(); refs_loc=set(); refs_equip=set()
for p in glob.glob(str(M / "common" / "**" / "*.txt"), recursive=True)+glob.glob(str(M / "events" / "*.txt")):
    s=Path(p).read_text(encoding="utf-8",errors="ignore")
    rel=Path(p).relative_to(M).as_posix()
    for m in re.finditer(r'(?m)^\s*(?:icon|picture)\s*=\s*([A-Za-z0-9_]+)',s): refs_icon.add((m.group(1),rel))
    for m in re.finditer(r'(?m)^\s*(?:name|desc|title)\s*=\s*([A-Z][A-Z0-9_\.]+)',s): refs_loc.add((m.group(1),rel))
    for m in re.finditer(r'(?m)^\s*custom_effect_tooltip\s*=\s*([A-Za-z0-9_\.]+)',s): refs_loc.add((m.group(1),rel))
    for m in re.finditer(r'(?m)^\s*show_ideas_tooltip\s*=\s*([A-Za-z0-9_\.]+)',s): refs_loc.add((m.group(1),rel))
    if "PRISM_" in rel or "portugal.txt" in rel:
        for m in re.finditer(r'(?m)^\s*GFX_focus_[A-Za-z0-9_]+',s): refs_icon.add((m.group(),rel))
print("== missing icons ==")
for k,rel in sorted(refs_icon):
    if k not in gfx: print(" ",k,rel)
print("== missing loc keys ==")
for k,rel in sorted(refs_loc):
    if k not in loc: print(" ",k,rel)
print("== equipment_bonus stat keys in PRISM files ==")
eq_refs=set()
for p in glob.glob(str(M / "common" / "ideas" / "PRISM_*.txt")):
    s=Path(p).read_text(encoding="utf-8",errors="ignore")
    for m in re.finditer(r'^\t\t\t([a-z0-9_]+)\s*=',s,re.M): eq_refs.add(m.group(1))
print(sorted(eq_refs))

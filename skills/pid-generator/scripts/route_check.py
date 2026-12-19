"""Reconcile PIDSheet schedule references with a separately verified connection list.

Only single-path, directed pieces, optionally split once at paired sheet
connectors. Branches or additional unidentified main paths fail this check.
This compares graph data. Visually verify the printed arrowheads and endpoints.
"""
import json
import sys
from pathlib import Path
from collections import Counter, defaultdict


def need(test, why):
    if not test:
        raise ValueError(why)


def trace(m, piece, nodes):
    ids=set(piece["nodes"])
    links=[(i,e["a"],e["b"]) for i,e in enumerate(m["edges"])
           if not e["minor"] and not e["signal"] and e["a"] in ids and e["b"] in ids]
    nxt={a:b for i,a,b in links}
    roots=set(nxt)-set(nxt.values())
    need(len(roots)==1 and len(nxt)==len(links), "Disconnected, cyclic or branched main path")
    seq=[roots.pop()]
    while seq[-1] in nxt:
        seq.append(nxt.pop(seq[-1]))
    need(not nxt and len(set(seq))==len(seq), "Broken or cyclic main path")
    chain=[nodes[n] for n in seq]
    need(all(n["kind"] not in ("nozzle","offpage","end") for n in chain[1:-1]),"Interior terminal on path")
    return chain, [i for i,a,b in links]


def reconcile(register, models):
    rows=register["connections"]
    table={str(row["ref"]):row for row in rows}
    need(table and len(table)==len(rows),"Empty or duplicate schedule references")
    aliases=register.get("boundary_names",{})
    sheets={m["drawing"]["number"] for m in models}
    need(len(sheets)==len(models) and all(sheets),"Missing or duplicate sheet IDs")
    boundaries=set(register.get("external_drawings",["BOUNDARY"]))
    need(not sheets & boundaries,"Overlapping internal and external drawing IDs")
    pieces=defaultdict(list)
    for m in models:
        sheet=m["drawing"]["number"]
        nodes={n["id"]:n for n in m["nodes"]}
        need(len(nodes)==len(m["nodes"]),sheet+": duplicate node ID")
        main=[i for i,e in enumerate(m["edges"]) if not e["minor"] and not e["signal"]]
        covered=[]
        for piece in m["pieces"]:
            refs=piece.get("schedule_refs",[])
            if not refs and not any(m["edges"][i]["a"] in piece["nodes"] and
                                    m["edges"][i]["b"] in piece["nodes"] for i in main):
                continue
            need(len(refs)==1,sheet+": each main piece needs one ScheduleRef")
            key=refs[0]
            need(key in table,sheet+": unexpected schedule key "+key)
            chain,ids=trace(m,piece,nodes)
            covered.extend(ids)
            need({m["edges"][i]["schedule_ref"] for i in ids if m["edges"][i].get("schedule_ref")}=={key},
                 key+": edge and piece references differ")
            for n,at_start in ((chain[0],True),(chain[-1],False)):
                if n["kind"]=="offpage":
                    need(n["incoming"]==at_start,key+": wrong connector direction")
                    if not n.get("utility"):
                        need(n.get("dwg") in sheets | boundaries,key+": missing peer sheet or undeclared boundary")
                    parts=n["text"].split("/")
                    if len(parts)>1:
                        need(parts[-1].strip()==key,key+": wrong printed connector reference")
                else:
                    need(n["kind"]=="nozzle",key+": unattached end")
                    need(n["owner"] in m["equipment"],key+": nozzle owner missing")
                    bad=("suction","inlet") if at_start else ("discharge","outlet")
                    need(n.get("nkind") not in bad,key+": nozzle direction conflicts with path")
            def name(n):
                if n["kind"]=="nozzle":
                    return n["owner"]
                label=n["text"].split("/")[0].strip()
                return aliases.get(label,label)
            pair=(name(chain[0]),name(chain[-1]))
            row=table[key]
            need(pair==(row["source"],row["destination"]),f"{key}: wrong endpoints {pair}")
            valves=[n.get("tag") for n in chain if n["kind"] in ("valve","check","cv","onoff","regulator")]
            need(all(valves),key+": untagged main valve. Review manually.")
            pieces[key].append((sheet,chain[0].get("dwg"),chain[-1].get("dwg"),valves))
        need(Counter(main)==Counter(covered),sheet+": unaccounted or double-counted main edges")
    need(set(pieces)==set(table),"Missing schedule paths "+str(sorted(set(table)-set(pieces))))
    checked=[]
    for key,row in table.items():
        parts=pieces[key]
        if len(parts)==2:
            parts.sort(key=lambda t:t[1] in sheets)
            a,b=parts
            need(a[0]!=b[0] and a[2]==b[0] and b[1]==a[0] and a[1] not in sheets and b[2] not in sheets,
                 key+": unpaired or reversed continuation")
        else:
            need(len(parts)==1 and not (set(parts[0][1:3]) & sheets),key+": invalid continuation count")
        valves=[v for part in parts for v in part[3]]
        need(valves==row["valves"],key+": wrong valve order "+str(valves))
        checked.append(dict(ref=key,source=row["source"],destination=row["destination"],
                            sheets=[part[0] for part in parts],valves=valves))
    return dict(scope="Directed main paths, sheet pairing and ordered valves only",checked=checked)


if __name__=="__main__":
    if len(sys.argv)<3:
        sys.exit("usage: python route_check.py register.json sheet_model.json [more_models ...]")
    data=[json.loads(Path(p).read_text(encoding="utf-8-sig")) for p in sys.argv[1:]]
    print(json.dumps(reconcile(data[0],data[1:]),indent=2))

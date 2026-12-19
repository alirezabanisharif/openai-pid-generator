"""Classify a proposed detail issue from a human-verified register and a drawing delta.

This module does not read arbitrary PDFs. A review of schedule rows alone is never
a P&ID detail issue. The presence check is independent of the engineering rules.
"""
import argparse
import json
from pathlib import Path

def known(x):
    if not isinstance(x,(int,float,str)) or isinstance(x,bool):
        return False
    s=str(x).strip().upper()
    return s not in {"","0","?","N/A","NA","TBC","TBD","NONE","NULL","UNKNOWN","-","—","–"} and not any(
        flag in s for flag in ("HOLD","UNCONFIRMED","MISSING","PENDING","UNSPECIFIED","NOT PROVIDED","NOT SUPPLIED","TBD","TBC"))

def check(data):
    rows=data.get("connections",[])
    if not isinstance(rows,list) or not all(isinstance(r,dict) for r in rows):
        raise ValueError("Provide a list of verified connection records")
    refs=[str(r.get("ref","")).strip() for r in rows]
    if len(set(refs))!=len(refs) or not all(known(x) for x in refs):
        raise ValueError("Each connection needs one distinct source key")
    if type(data.get("training")) is not bool:
        raise ValueError("Set training to true for isolated examples or false for project reviews")
    missing={f:[key for key,r in zip(refs,rows) if not known(r.get(f))]
             for f in ("line_id","size","class_code")}
    available=data.get("class_sources",{})
    absent=sorted({str(r.get("class_code")).strip() for r in rows
            if known(r.get("class_code")) and not known(available.get(str(r["class_code"]).strip()))})
    changes=data.get("physical_changes",[])
    if not isinstance(changes,list):
        raise ValueError("Supply a list of changes, excluding legends, schedules and title blocks")
    valid=[c for c in changes if isinstance(c,dict) and c.get('kind') in
           ("isolation","drain","vent","bypass","reducer","strainer","instrument","signal","trap","class_break","line_tag","other_piping")
           and str(c.get('ref','')).strip() in refs and known(c.get("item")) and known(c.get("basis"))]
    gaps=[]
    if not rows: gaps.append("Connection register missing")
    if any(missing.values()): gaps.append("Line list incomplete")
    if not available or absent: gaps.append("Referenced class sheets missing")
    if data.get("controls_in_scope",True) and not known(data.get("control_source")):
        gaps.append("Instrument or control basis missing")
    if not valid: gaps.append("No supported physical or instrument change recorded on the drawing")
    if len(valid)!=len(changes): gaps.append("One or more change records are unsupported")
    label=("REVIEW ONLY" if not valid else "PARTIAL DETAIL" if gaps else "DETAILED DRAFT FOR REVIEW")
    if data["training"]: label="TRAINING / "+label
    return dict(status=label,connections=len(rows),open_cells=sum(map(len,missing.values())),
                missing_by_field=missing,classes_without_source=absent,documented_changes=len(valid),
                open_items=gaps,limit="Checks recorded evidence only. Verify each delta on the drawing. No class or design approval.")

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("register",type=Path)
    cli.add_argument("--out",type=Path)
    a=cli.parse_args()
    out=json.dumps(check(json.loads(a.register.read_text(encoding="utf-8-sig"))),indent=2)
    if a.out: a.out.write_text(out+"\n",encoding="utf-8")
    print(out)

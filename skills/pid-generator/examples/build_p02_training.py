"""Two-sheet drafting exercise, completely separate from any project issue.
Use scripts/generate.py p02-training --level detailed --out NEW_DIRECTORY.
The fixed data is illustrative and cannot establish project specifications.
"""
from pathlib import Path
import csv
import json
import os
import sys
import re

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"scripts"))
from pid_sheet import (PIDSheet, Valve, Check, Gap, Turn, ControlValve,
                       Tap, FlowElement, Strainer, SteamTrap, Drain)
from pypdf import PdfWriter, PdfReader

BASIS = HERE/"p02_training"
IDS = ("TR-500-01","TR-500-02")
REFS = ("123578BCFG","3456ADE")
NAVY, TEAL, SILVER, RUST = "#162f45","#096b67","#a4b7c3","#984316"
DETAIL = False
OUT = None

def require(test, explanation):
    if not test:
        raise ValueError(explanation)

def table(file, key):
    with (BASIS/file).open(encoding="utf-8-sig",newline="") as src:
        rows=list(csv.DictReader(src))
    data={r[key]:r for r in rows}
    require(len(data)==len(rows),f"Duplicate key in {file}")
    return data

def check_inputs():
    global lines,classes,loops
    lines=table("lines.csv","ref")
    classes=table("classes.csv","class_code")
    loops=table("loops.csv","final")
    require(set(lines)==set("12345678ABCDEFG"),"This exercise requires all 15 schedule keys.")
    require(len(set(row["sample_id"] for row in lines.values()))==15,"Repeated line ID")
    require(len(loops)==6,"Six test loops are required.")
    for ref,row in lines.items():
        code=row["class_code"]
        require(code in classes,"Missing class for "+ref)
        spec=classes[code]
        require(row["nps_in"] in spec["allowed_nps_in"].split(),"Unlisted test size on "+ref)
        require(re.fullmatch(r"[A-Z]{1,4}-[0-9]{5}",row["sample_id"]) and
                row["sample_id"].split("-")[0] in spec["allowed_commodities"].split(),
                "Bad training line or class for "+ref)
        require(spec['block_symbol']=='gate' and spec['check_symbol']=='check',
                "Unsupported valve symbols")
        row["label"]=row["nps_in"]+'"-'+row["sample_id"]+"-"+code
    for v,row in loops.items():
        require(len({row[k].split("-")[1] for k in ("controller","transmitter","final")})==1,
                "Inconsistent loop number for "+v)
        require(row["graphic_fail_code"] in ("FO","FC"),"Missing training symbol for "+v)
        require(row["controlled_ref"] in lines, "Unknown connection for "+v)
    require((BASIS/"BASIS.md").is_file(), "Missing training basis")

def tag(k):
    return lines[k]["label"]

def tx(d,x,y,s,size=11,b=False,color=NAVY,align="start"):
    d.t(x,y,s,size=size,weight="bold" if b else "normal",fill=color,anchor=align,internal=True)

def rule(d,x,y,x2,color=SILVER,w=.9):
    d._ln(x,y,x2,y,w=w,color=color)

def deco(d,i,units):
    # Equipment and loop registers are kept clear of the pipework.
    title=["Feed, column and kettle reboiler","Condenser, reflux drum and distillate"][i]
    desc="DETAILED" if DETAIL else "CONCEPTUAL"
    tx(d,52,55,"ETHANOL RECOVERY     /     TRAINING SET     /     "+desc+" P&ID     /     "+d.dwg_no,12,True,TEAL)
    tx(d,52,87,title,22,True)
    tx(d,1295,89,"SOURCE P02   /   PROJECT HOLDS 01-07 OPEN",11,True,RUST,"end")
    rule(d,50,106,1300,NAVY,1.3)
    rule(d,50,978,1300,NAVY,1.3)
    tx(d,51,1003,"EQUIPMENT   /   P02",12,True,TEAL)
    tx(d,698,1003,"TRAINING LOOPS   /   PROPOSED",12,True,TEAL)
    rule(d,51,1014,648)
    rule(d,698,1014,1299)
    for k,(eq,name,comment) in enumerate(units):
        y=1036+k*25
        tx(d,51,y,eq,11.5,True)
        tx(d,143,y,name,11.5)
        tx(d,358,y,comment,11)
        d.equipment[eq]["callout"]={"NAME":name,"BASIS":comment}
    for k,l in enumerate(x for x in loops.values() if x["sheet"]==str(i+1)):
        y=1036+28*k
        for x,key in [(699,"service"),(885,"transmitter"),(977,"controller"),(1079,"final")]:
            tx(d,x,y,l[key],11.5,key!="service")
        tx(d,1194,y,"REF  "+l["controlled_ref"],11.5,True,TEAL)
    rule(d,51,1126,1300)
    tx(d,51,1145,"TRAINING ONLY    /    Line tags, sizes, classes, instruments and failure codes are fictional. All project decisions remain on HOLD.",11,True,RUST)
    tx(d,1298,1145,"SHEET 0%d   /   02"%(i+1),11,True,NAVY,"end")
    # Use free space inside the right-hand notes column.
    x=1330
    tx(d,x,534,"CONNECTION KEY    /    TEST DATA",11,True,TEAL)
    rule(d,x,542,1640,NAVY)
    for col,name in [(x,"REF"),(x+36,"SERVICE"),(x+172,"SAMPLE LINE")]:
        tx(d,col,556,name,9,True)
    for j,k in enumerate(REFS[i]):
        y=571+j*13
        tx(d,x,y,k,10,True,TEAL)
        tx(d,x+36,y,lines[k]["service"],9.8)
        tx(d,x+172,y,tag(k),9.8,True)
    rule(d,x,697,1640)
    tx(d,x,716,"1-8 = PFD streams     /     A-G = P02 schedule keys",10,True)
    tx(d,x,734,"Dashed lines = signals     /     Solid lines = piping",10)

def sheet(i):
    d=PIDSheet(["Feed, column, reboiler and bottoms","Overhead, reflux and distillate"][i],
           IDS[i],rev="D01" if DETAIL else "C01",sheet=f"{i+1} of 2",
           project="Ethanol training",unit="500  /  Training",
           company="P&ID Generator",detail="detailed" if DETAIL else "conceptual",
           status="TRAINING ONLY",scale="NTS")
    d.revision("P01","2026-12-18","Source concept","","","")
    d.revision("P02","2026-12-18","Source schedule","","","")
    d.revision("C01","2026-12-18","Training loops","","","")
    if DETAIL:
        d.revision("D01","2026-12-18","Training stations","","","")
    d.ref_drawing("Source schedule","PID-500-001 / P02")
    d.ref_drawing("Source process diagram","PFD-500-001 / A")
    d.ref_drawing("Legend and exercise basis","BASIS.md")
    d.ref_drawing("Paired training sheet",IDS[1-i])
    for u in (("LPS","LPC") if i==0 else ("CWS","CWR")):
        d.utility_pid(u,"Boundary only / HOLD 06")
    d.general_note("P02 contains no line list, class sheets or control narrative.")
    d.general_note("HV and NRV tags are P02 proposals. The rest are training data.")
    d.general_note("Review duty, relief, alarms, trips and drain destinations.")
    d.general_note("D01 adds stations, vents, drains and suction strainers." if DETAIL else "The same six proposed loops carry into D01.")
    d.holds.extend(["01   Control narrative and protective logic","02   Valve selection and isolation",
                    "03   Kettle circulation and heat duty","04   Pump duty and delivery pressure",
                    "05   Relief and vacuum protection","06   Utilities and return conditions","07   Project line and class data"])
    return d

def h(k,n=0,side=1):
    return Valve('gate',tag=lines[k]['p02_valves'].split()[n],label_side=side)

def station(d,a,b,ref,final,cx,way="right",up=True,before=()):
    # Draw both levels with the actuator and instruments at the same coordinates.
    dt=1 if way=="right" else -1
    dist=lambda m,n: (n-m)*dt
    require(abs(a[1]-b[1])<.001,"Non-horizontal control station")
    base=22+(100 if DETAIL else 0)
    used=sum(e.length+(0 if isinstance(e,Gap) else 12) for e in before)
    lead=dist(a[0],cx)-base-used
    tail=dist(cx,b[0])-(62 if DETAIL else 10)
    require(lead>=0 and tail>0,f"Insufficient station space on {ref}: {lead}, {tail}")
    cv=ControlValve(final,loops[final]["graphic_fail_code"])
    r=d.cv_station(a,way,cv,tag=tag(ref),before=list(before)+[Gap(lead)],
                   bypass_side=dt if up else -dt,h=64,tail=tail)
    require(abs(r.end[0]-b[0])<0.01 and abs(r.points[final][0]-cx)<.01,final)
    return r

def signal(d,sensor,final,run,y,via=None):
    f,num=loops[final]["controller"].split("-")
    dest=run.points[final]
    ctrl=d.balloon(dest[0],y,f,num,loc="central",kind="dcs",r=16)
    d.sig(sensor,ctrl,via=via)
    d.sig(ctrl,dest)
    return ctrl

def pump(d,x,y,p):
    item=d.pump_c(x,y,p,tag_pos="side")
    d.pump_vent_drain(item,to="HOLD")
    return item

def inlet(d,a,b,ref):
    bits=[h(ref,side=-1)]
    if DETAIL: bits.extend([Gap(10),Strainer(temporary=True,label_side=-1)])
    avail=b[0]-a[0]-sum(el.length+(0 if isinstance(el,Gap) else 10) for el in bits)
    require(avail>0 and abs(a[1]-b[1])<0.01, "Inlet spacing")
    return d.run(a,"right",bits,gap=10,tail=avail,tag=tag(ref))

def discharge(d,p,ref,y,pi,vertical=False):
    a=p["discharge"]
    check=Check(tag=lines[ref]["p02_valves"].split()[0],label_side=1 if vertical else -1)
    bits=[Tap("PI",pi,side=1 if vertical else -1,dist=51),Gap(16),check,Gap(21),h(ref,1,side=1 if vertical else -1)]
    if vertical:
        bits.insert(0,Gap(34))
        delta=a[1]-y-sum(e.length+(0 if isinstance(e,Gap) else 12) for e in bits)
        require(delta>7,"Insufficient discharge riser")
        return d.run(a,"up",bits+[Gap(delta),Turn("right")],arrow=False,tail=14).end
    return d.run(a,"up",[Gap(a[1]-y),Turn("right"),Gap(28)]+bits,arrow=False,tail=22).end

def first():
    d=sheet(0)
    col=d.column(650,211,116,450,"C-101",tag_pos="inside",trays=[(.08,""),(.28,""),(.42,"FEED"),(.62,""),(.74,"")])
    top=d.nozzle(col,"top",.5,kind="outlet",label="N1")
    feed=d.nozzle(col,"left",.42,kind="inlet",label="N2")
    reflux=d.nozzle(col,"right",.08,kind="inlet",label="N3")
    vapour=d.nozzle(col,"right",.55,kind="inlet",label="N4")
    base=d.nozzle(col,"bottom",.37,kind="outlet",label="N5")
    tw=d.nozzle(col,"right",.28,kind="instrument",label="TW")
    lt=d.nozzle(col,"left",.84,kind="instrument",label="L1")
    lg=d.nozzle(col,"left",.965,kind="instrument",label="L2")
    ov=d.offpage((1176,158),"right","E-101   /   3",IDS[1])
    d.pipe(top,ov,tag=tag("3"),service="gas",via=[(top[0],158)])
    rf=d.offpage((1286,reflux[1]),"left","P-102   /   5",IDS[1],incoming=True)
    d.pipe(rf,reflux,tag=tag("5"))
    d.note_at(52,146,d.note("Feed enters C-101 via P-101. Tray count is schematic."))
    tx(d,52,171,"Feed     /     20 wt% ethanol",13,True)
    tx(d,52,192,"10,000 kg/h on the illustrative balance basis",11)
    tx(d,52,213,"Instrument loops below belong to the exercise only.",11,False,TEAL)
    p=pump(d,310,610,"P-101")
    inlet(d,d.offpage((48,610),"right","FEED   /   1","BOUNDARY",incoming=True),p['suction'],"1")
    a=discharge(d,p,"2",feed[1],"0111",vertical=True)
    run=station(d,a,feed,"2","FV-0101",508,before=[Gap(10),FlowElement("0101",dist=132)])
    signal(d,run.points["FT-0101"],"FV-0101",run,feed[1]-132)
    # Generic shell-and-tube symbol. The register identifies the source kettle duty.
    e=d.hx_st(820,499,169,"E-102",h=80)
    ret=d.nozzle(e,"top",.34,kind="outlet",label="N1")
    kin=d.nozzle(e,"bottom",.12,kind="inlet",label="N2")
    kout=d.nozzle(e,"bottom",.90,kind="outlet",label="N3")
    steam=d.nozzle(e,"right",kind="inlet",label="T1")
    condensate=d.nozzle(e,"right-bottom",kind="outlet",label="T2")
    d.pipe(ret,vapour,tag=tag("C"),via=[(ret[0],vapour[1])],service="gas")
    d.pipe(base,kin,tag=tag("7"),via=[(base[0],687),(kin[0],687)])
    d.note_at(746,672,d.note("Stream 7 is a net balance reference. Gross kettle circulation and boil-up remain open. E-102 uses a generic exchanger symbol."))
    lps=d.offpage((1296,steam[1]),"left","LPS",utility=True,incoming=True)
    tv=station(d,lps,steam,"F","TV-0102",1092,way="left",before=[h("F",side=1)])
    temp=d.instrument_on(tw,"TT","0102","right",dist=60)
    signal(d,temp,"TV-0102",tv,tw[1])
    retpt=d.offpage((1240,657),"right","LPC",utility=True)
    bits=([Valve("gate"),SteamTrap(),Valve("gate")] if DETAIL else [])
    end=d.run(condensate,"down",[Gap(657-condensate[1]),Turn("right"),Gap(38)]+bits,
              tag=tag("G"),tail=retpt[0]-condensate[0]-38-sum(e.length+12 for e in bits))
    require(end.end==retpt,"Condensate termination")
    b=pump(d,349,866,"P-103")
    q=(140,866)
    d.pipe(kout,q,via=[(kout[0],740),(q[0],740)],arrow=False)
    inlet(d,q,b["suction"],"B")
    a=discharge(d,b,"8",788,"0112")
    out=d.offpage((1176,788),"right","BOTTOMS   /   8","BOUNDARY")
    lv=station(d,a,out,"8","LV-0104",727,up=False)
    level=d.instrument_on(lt,"LT","0104","left",dist=60)
    d.instrument_on(lg,"LG","0104","left",dist=60)
    master=d.balloon(461,lt[1],"LIC","0104",kind="dcs",loc="central",r=16)
    d.sig(level,master)
    signal_ref(d,"LIC","0104",727,918,lv.points["LV-0104"])
    d.note_at(761,923,d.note("Both LIC-0104 symbols represent one function. It acts on LV-0104 in this exercise only."))
    tx(d,1168,832,"0.1 wt% ethanol",11,True,TEAL)
    deco(d,0,[("P-101","Feed pump","Feed boundary to column"),("C-101","Distillation column","Overhead to sheet 02"),
              ("E-102","Kettle reboiler","Vapour return to column"),("P-103","Bottoms pump","Product to boundary")])
    return d

def signal_ref(d,func,loop,x,y,dest):
    ref=d.balloon(x,y,func,loop,kind="dcs",loc="central",r=16)
    d.sig(ref,dest)
    return ref

def second():
    d=sheet(1)
    e=d.hx_st(370,326,230,"E-101",h=68)
    ein=d.nozzle(e,"top",.32,kind="inlet",label="N1")
    eout=d.nozzle(e,"bottom",.83,kind="outlet",label="N2")
    cws=d.nozzle(e,"left",kind="inlet",label="T1")
    cwr=d.nozzle(e,"right",kind="outlet",label="T2")
    ov=d.offpage((48,155),"right","C-101   /   3",IDS[0],incoming=True)
    v=d.run(ov,"right",[Gap(ein[0]-ov[0]),Turn("down"),Gap(42),Tap("PT","0201",dist=62)],
            tag=tag("3"),tail=ein[1]-155-42-26,service="gas")
    require(v.end==ein,"Condenser overhead termination")
    supply=d.offpage((48,cws[1]),"right","CWS",utility=True,incoming=True)
    d.run(supply,"right",[Gap(26),Valve("gate")],tag=tag("D"),tail=cws[0]-supply[0]-56)
    water=d.offpage((1247,cwr[1]),"right","CWR",utility=True)
    pv=station(d,cwr,water,"E","PV-0201",910)
    t=v.points['PT-0201']
    signal(d,t,"PV-0201",pv,t['cy'])
    d.note_at(955,213,d.note("The pressure loop is a drawing exercise. Confirm control philosophy and condenser response independently. No relief function is implied."))
    drum=d.vessel_h(455,506,320,117,"V-101")
    din=d.nozzle(drum,"top",(eout[0]-455)/320,kind="inlet",label="N1")
    suction=d.nozzle(drum,"bottom",.25,kind="outlet",label="N2")
    product=d.nozzle(drum,"bottom",.73,kind="outlet",label="N3")
    level=d.nozzle(drum,"right",.48,kind="instrument",label="L1")
    lg=d.nozzle(drum,"left",.48,kind="instrument",label="L2")
    d.pipe(eout,din,tag=tag("4"))
    d.instrument_on(lg,"LG","0203","left",dist=58)
    level_b=d.instrument_on(level,"LT","0203","right",dist=58)
    dest=d.offpage((1175,692),"right","DISTILLATE   /   6","BOUNDARY")
    q=(product[0],692)
    d.pipe(product,q,arrow=False)
    lv=station(d,q,dest,"6","LV-0203",1032,before=[Gap(54),h("6")])
    signal(d,level_b,"LV-0203",lv,level[1])
    tx(d,1179,669,"90 wt% ethanol",11,True,TEAL)
    d.note_at(1180,749,d.note("Distillate leaves V-101 directly, independent of P-102. No export pump is added. Delivery pressure remains open under HOLD 04."))
    p=pump(d,349,866,"P-102")
    q=(140,866)
    d.pipe(suction,q,via=[(suction[0],714),(q[0],714)],arrow=False)
    inlet(d,q,p["suction"],"A")
    a=discharge(d,p,"5",788,"0211")
    rf=d.offpage((1175,788),"right","C-101   /   5",IDS[0])
    fv=station(d,a,rf,"5","FV-0202",890,up=False,before=[Gap(72),FlowElement("0202",side=-1,dist=130)])
    signal(d,fv.points["FT-0202"],"FV-0202",fv,918)
    d.note_at(937,923,d.note("The sample flow controller illustrates reflux measurement and control. The PFD mass ratio of 2.5 does not define a controller setpoint."))
    tx(d,53,468,"Reflux and distillate",14,True)
    tx(d,53,490,"Two independent drum outlets",11,False,TEAL)
    tx(d,53,511,"No standby pump or product rerouting",11)
    deco(d,1,[("E-101","Total condenser","Overhead from sheet 01"),("V-101","Reflux drum","Independent product outlet"),
              ("P-102","Reflux pump","Return to sheet 01")])
    return d


def sequence(m,piece):
    ids=set(piece['nodes'])
    links=[(e["a"],e["b"]) for e in m["edges"] if not e["minor"] and not e["signal"]
           and e["a"] in ids and e["b"] in ids]
    nxt=dict(links)
    roots=set(nxt)-set(nxt.values())
    require(len(roots)==1 and len(nxt)==len(links),"Branch or disconnected main line")
    path=[roots.pop()]
    while path[-1] in nxt:
        path.append(nxt.pop(path[-1]))
    require(len(links)+1==len(path)==len(set(path)),"Incomplete or cyclic path")
    # A station drain is a minor branch of the same piece, never a serial process item.
    other=ids-set(path)
    N={n['id']:n for n in m['nodes']}
    branches=[u for u in path if N[u].get("role")=="drain"]
    require(len(other)==2*len(branches),"Unexplained off-path nodes")
    minor={(e["a"],e["b"]) for e in m["edges"] if e["minor"]}
    for branch in branches:
        valves=[v for v in other if N[v]["kind"]=="valve" and N[v].get('role')=='drain' and (branch,v) in minor]
        require(len(valves)==1 and sum(1 for v in other if N[v]["kind"]=="end" and N[v].get("role")=="drain" and (valves[0],v) in minor)==1, "Disconnected station drain")
    return path

def endpoint(n):
    if n["kind"]=="offpage":
        return {"FEED":"Feed boundary","BOTTOMS":"Bottoms boundary",
                "DISTILLATE":"Distillate boundary"}.get(n['text'].split()[0],n['text'].split()[0])
    require(n["kind"]=="nozzle","Open connection")
    return n['owner']

def verify(models):
    require(len(models)==2,"Expected a pair of drawings")
    equipment=[item for m in models for item in m['equipment']]
    require(len(equipment)==7 and set(equipment)==set("P-101 C-101 E-101 V-101 P-102 E-102 P-103".split()),"Equipment mismatch")
    station_count=0
    valves=[]
    verified=[]
    for i,m in enumerate(models):
        N={n["id"]:n for n in m["nodes"]}
        edges={(e['a'],e['b']) for e in m['edges']}
        tagged=[p for p in m['pieces'] if p['tags']]
        pieces={p['tags'][0]:p for p in tagged}
        require(len(tagged)==len(REFS[i]) and set(pieces)=={tag(k) for k in REFS[i]},"Line set mismatch")
        chains={key:sequence(m,pieces[tag(key)]) for key in REFS[i]}
        for key,path in chains.items():
            row=lines[key]
            chain=[N[x] for x in path]
            require(endpoint(chain[0])==row["source"] and endpoint(chain[-1])==row["destination"],
                    "Changed endpoints on "+key)
            present=[n['tag'] for n in chain if n.get('tag','') and n['tag'].startswith(('HV-','NRV-'))]
            if chain[0].get('dwg')!=IDS[1-i]:
                require(present==row["p02_valves"].split(),"Changed valve order on "+key)
            valves+=present
            if key in "35":
                ends=[n for n in (chain[0],chain[-1]) if n["kind"]=="offpage"]
                require(len(ends)==1 and ends[0]["dwg"]==IDS[1-i] and
                        ends[0]["incoming"]==((i==0)==(key=="5")) and
                        ends[0]["text"].split()[-1]==key,"Unpaired continuation on "+key)
        if DETAIL:
            for k in (("1","B") if not i else ("A",)):
                require(any(N[n]["kind"]=="strainer" for n in chains[k]),"Missing suction strainer on "+k)
        signals=[(N[s["a"]].get("tag"),N[s["b"]].get("tag")) for s in m["signals"]]
        for final,lp in loops.items():
            if int(lp['sheet'])!=i+1:
                continue
            sensor,ctrl=lp['transmitter'],lp['controller']
            require(signals.count((sensor,ctrl))==signals.count((ctrl,final))==1, "Broken loop "+final)
            match=[n for n in N.values() if n.get('tag')==sensor]
            require(len(match)==1, "Sensor mismatch "+sensor)
            on=lp['measurement']
            require(any((n["id"],match[0]["id"]) in edges and
                        (n['id'] in chains[on] if on in chains else n.get("owner")==on)
                        for n in N.values()),"Wrong measurement point "+sensor)
            ordered=chains[lp["controlled_ref"]]
            v=[u for u,n in enumerate(ordered) if N[n].get("tag")==final]
            require(len(v)==1 and N[ordered[v[0]]].get('fail')==lp['graphic_fail_code'],"Wrong final element "+final)
            if DETAIL:
                j=v[0]
                block=[N[n]['kind'] for n in ordered[j-3:j+3]]
                require(block==['tee','valve','branch','cv','valve','tee'] and
                        N[ordered[j-2]].get('vtype')==N[ordered[j+1]].get('vtype')=='gate'
                        and N[ordered[j-1]].get('role')=='drain',"Incomplete station "+final)
                require(sum(1 for n in m["nodes"] if n.get("role")=="bypass"
                           and (ordered[j-3], n["id"]) in edges and (n["id"],ordered[j+2]) in edges)==1,
                        "Disconnected bypass "+final)
                station_count+=1
            verified.append([sensor,ctrl,final])
        require(sum(1 for n in m['nodes'] if n.get('role')=='bypass')==(3 if DETAIL else 0),
                "Bypass count differs from requested level")
    require(len(verified)==6 and len(valves)==11 and set(valves)==
            {f"HV-{n:02}" for n in range(1,9)}|{f"NRV-{n:02}" for n in range(1,4)},"Source identity mismatch")
    return {"equipment":sorted(equipment),"connection_keys":list(lines),"retained_valves":sorted(valves),
            "signal_chains":verified,"stations_with_bypass":station_count,"matched_offpage_refs":["3","5"]}

def issue(duo):
    models=[s.model() for s in duo]
    result=verify(models)
    key=duo[0].rev
    title='P02-Training-'+key
    merger=PdfWriter()
    for d in duo:
        stem=d.dwg_no+'-'+d.rev
        p=PdfReader(OUT/(stem+".pdf")).pages[0]
        require(abs(float(p.mediabox.width)-1190.55)<.25 and abs(float(p.mediabox.height)-841.89)<.25,"A3 size mismatch")
        merger.add_page(p)
        merger.add_outline_item(d.title_,len(merger.pages)-1)
    merger.add_metadata({'/Title':'Ethanol drawing exercise | '+key,'/Subject':'Training only. All P02 project holds remain open.'})
    merger.write(OUT/(title+'.pdf'))
    from detail_gate import check
    scope=check(dict(training=True,connections=[dict(ref=k,line_id=v["sample_id"],
        size=v["nps_in"],class_code=v["class_code"]) for k,v in lines.items()],
        class_sources={c:"classes.csv" for c in classes},control_source="loops.csv",
        physical_changes=[dict(ref=v["controlled_ref"],kind="bypass",
                         item=f"{k}, sheet {v['sheet']}",basis="BASIS.md") for k,v in loops.items()] if DETAIL else []))
    if DETAIL:
        require(scope["status"]=="TRAINING / DETAILED DRAFT FOR REVIEW","Incomplete training evidence")
    summary={'detail_evidence':scope if DETAIL else None,'training_only':True,'source':'PID-500-001 P02','project_holds_open':list(range(1,8)),
             'drawing_level':duo[0].detail,'exercise_revision':key,'fictional_lines':lines,
             'fictional_classes':classes,'fictional_loops':loops,'verified':result,
             'revision_history':duo[0].revs,'drawings':models,
             'sheet_findings':{s.dwg_no:[dict(rule=f.rule,severity=f.severity,item=f.item,message=f.msg)
                              for f in s._findings] for s in duo}}
    (OUT/(title+'.json')).write_text(json.dumps(summary,indent=2,default=str),encoding="utf-8")
    overview=["# Ethanol drawing exercise / "+key,"",
        "**Training only.** All seven project holds remain open. No P02 approval or issue for construction.",
        "","## What changed","",
        "|Revision|Scope|","|---|---|",
        "|P01|Source concept with 11 provisional HV and NRV tags.|",
        "|P02|Added A-G, recorded the connection schedule and removed the implied drum level. Source line data remain on hold.|",
        "|C01|Split the training drawing at connections 3 and 5, assigned fictional tags to the 15 connections, and added six sample control loops, three pump pressure indicators and two level gauges.|"]
    if DETAIL:
        overview+=["|D01.1|Added upstream and downstream blocks, a station drain and a valved bypass at each of the six control valves.|",
                   "|D01.2|Added suction strainers, casing vents and drain stubs on the three pumps. Drain destinations remain open.|",
                   "|D01.3|Added the test trap and two isolation valves on G. Retained the original process connections.|"]
    overview+=["","## Tests performed","",
        "- Validated fixture keys, sample line IDs, allowed commodity codes and nominal sizes against the four test class records.",
        "- Walked all 15 connection paths across two sheets. Matched endpoints, retained 7 equipment tags and checked 11 provisional valves in flow order.",
        "- Matched the overhead and reflux continuation labels, sheet numbers, line tags and directions.",
        "- Traced each sensor to its measurement and each final valve to its line. Matched signals by function tag, including the repeated LIC-0104 reference.",
        f"- Verified {result['stations_with_bypass']} valved bypasses against the requested level. Checked the merged A3 page dimensions.",
        "- Ran the sheet and graph rules including visible routing checks. The findings below remain open.",
        "","|Sheet|Errors|Warnings|Crossings|Report|","|---|---:|---:|---:|---|"]
    for s in duo:
        errors=sum(f.severity=="error" for f in s._findings)
        warn=sum(f.severity=="warning" for f in s._findings)
        overview.append(f"|{s.dwg_no}|{errors}|{warn}|{len(s.crossings())}|[Rule findings]({s.dwg_no}-{s.rev}_review.md)|")
    overview+=["","## Limits","",
        "No original line number, size, class, device action or safeguard was confirmed. "
        "Test-class membership is a data check only. No project class compliance, hydraulic study, thermal or pressure relief sizing, safety assessment, trip validation, native Visio rendering or plant verification was performed.",
        "","The two-sheet model records the fixture, checks and all findings. Each single-sheet JSON contains local geometry and graph data. "
        "Report a valve, signal or crossing as confirmed only after checking the relevant drawing."]
    (OUT/(title+'-Review.md')).write_text('\n'.join(overview)+'\n',encoding="utf-8")
    print("Training only. Verified 6 signal chains and",result["stations_with_bypass"],"stations with bypass.")

def run(detail,out,quick=False):
    global DETAIL,OUT
    require(detail in ('detailed','conceptual'),"Explicit drawing level required.")
    DETAIL=detail=="detailed"
    OUT=Path(out)
    OUT.mkdir(exist_ok=True,parents=True)
    check_inputs()
    duo=[]
    for ix,draw in enumerate((first,second)):
        d=draw()
        name=d.dwg_no+"-"+d.rev
        d.save(str(OUT/(name+".svg")),formats=("pdf",) if quick else ("pdf","png","vsdx"),dpi=300)
        if not quick:
            # Store the print density alongside the pixel dimensions, without resampling.
            import struct, zlib
            pic=OUT/(name+".png")
            raw=pic.read_bytes()
            require(raw[:8]==b"\x89PNG\r\n\x1a\n" and raw[12:16]==b"IHDR","Bad PNG")
            pos=33
            chunks=[raw[:pos]]
            phys=b"pHYs"+struct.pack(">IIB",11811,11811,1)
            chunks.append(struct.pack(">I",9)+phys+struct.pack(">I",zlib.crc32(phys)))
            while pos<len(raw):
                length=int.from_bytes(raw[pos:pos+4],"big")+12
                if raw[pos+4:pos+8]!=b"pHYs":
                    chunks.append(raw[pos:pos+length])
                pos+=length
            pic.write_bytes(b"".join(chunks))
        require(d._notes_bottom<521,"Right panel overflow")
        duo.append(d)
    issue(duo)
    return duo

if __name__=="__main__":
    run(sys.argv[1],os.environ.get("PID_OUTPUT","."),quick="--quick" in sys.argv)

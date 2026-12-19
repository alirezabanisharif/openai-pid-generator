# Building a P&ID with the full engine

The installation ZIP includes the engine, sample Python files and a rulebook. All coordinates in the API are drawing units from the upper left. The default 1680 × 1188 canvas is fitted to A3 landscape. Read the example source before choosing clearances. Work from a copy and keep the scripts directory on the Python import path.

## Establish a drawing basis

Keep the source drawing number and revision separate from the new sheet number. Record service, origin, destination, equipment and nozzle tags, line identifiers, connected instruments, valve positions and open items. Carry process tags over from the PFD. Give duty and standby units individual suffixes when the basis specifies them. Use the project legend. The included rulebook draws on ISA-5.1 and ISO 10628 conventions. It covers selected practices and does not establish a compliance finding.

### Minimal sheet setup

```python
from pid_sheet import PIDSheet, Valve, Check, Gap, Tap
sheet = PIDSheet("Transfer line", "PID-101", detail="conceptual", status="IFR",
                 project="Training", rev="A", sheet="1 of 1")
sheet.revision("A", "", "Review draft", "", "", "")
sheet.general_note("Illustrative line identifiers. Sizes and ratings require confirmation.")
# Supply the project legend reference and drawing geometry before saving.
```

## Drawing sequence

1. Keep one to three major equipment groups per sheet. Equipment helpers include `vessel_h`, `vessel_v`, `column`, `tank`, `hx_st`, `pump_c`, `pump_pd` and `compressor`. Use `callout(tag, name, data)` with a list of label and value pairs. Add only known data.
2. `nozzle(eq, side, fraction, kind=..., size=..., label=...)` returns a connection point. A pump returns its own suction, discharge and motor locations. Leave room for branches and labels. Keep straight tag runs around 120 units or longer when possible.
3. Connect points with `pipe(a,b,tag=...)` or use `run(start,direction,items,tag=...)` for a routed series. Build runs in flow order with Valve, Check, Tee, Turn, Gap, Tap and FlowElement. Use Reducer, Strainer, SpecBreak, Drain, Vent, Blind and SteamTrap only when the design supports them. Account for size and class changes. Put a tag on each independent segment. Use the original tag for each continuation.
4. See `examples/build_ethanol_column_pid.py` for a control station and paired off-page lines. The helpers `pump_suction`, `pump_discharge`, `cv_station` and `psv` illustrate drawing patterns only. Confirm arrangements and design parameters independently.
5. Place field instruments using `instrument_on` and panel functions using `balloon`. Connect with `sig(a,b,kind=...)`. Preserve signal type and direction. Keep the same loop number for associated functions. Repeated reference bubbles must identify the same device. Keep control and independent protection functions distinct.
6. Use `ref_drawing`, `utility_pid`, `note`, `note_at` and `hold` to identify boundaries, references and missing information. Resolve every inter-sheet pair in both directions. Record which external sheets are outside the package.
7. Save a newly built sheet with `sheet.save("transfer.svg")`. For 300 dpi PNG use `sheet.save("transfer.svg", dpi=300)` instead. Review the rendered result and rerun from the start after edits. VSDX contains editable shapes, without links to a plant database.

## Files and checks

The full examples write to PID_OUTPUT or the working directory. Use `scripts/generate.py` to set the destination explicitly. Use a fresh destination for each job. The full model contains equipment, nodes, tagged segments, connectors and crossing coordinates. The Markdown file lists findings and review limits. `references/pid-rules.md` identifies judgement items. Automated coverage depends on the drawing level. A crossing may be intentional. Check that the gap and connection dot match the drawing's meaning.

For independent verification run `python tests/test_pid_rules.py` from the skill folder. For an existing PDF use the separate reader and checker described in `reader/READING.md`. Exercise inputs in `examples/check-demo` and `examples/check-demo2` include intentional mistakes. Never reuse those projects as design templates.


## Establish the issue status before exporting

1. Inspect the source revisions. Identify which pages contain process geometry. Record the line list, actual class sheets and control documents available for this job. An unfilled schedule can establish topology while leaving every line attribute unresolved.
2. Keep PFD stream IDs, equipment or valve tags, reference letters and project line numbers separate. Preserve provisional valve status and record any conflicts before changing topology.
3. For each physical or instrumentation change record the line or connection key, tag, source document and sheet location. Compare the rendered result with the requested level. Classify schedule-only changes as review only. Use partial detail for a supported subset with unresolved scope. With no visible changes to the agreed concept, a new revision or a restyled drawing does not meet the detailed request.
4. Save the verified register as JSON for `python scripts/detail_gate.py REGISTER.json --out scope.json`. This is a data completeness check, not an automatic PDF reader. Add all in-scope connections and cite actual class and control sources if present. The example below records a single unresolved row.

```json
{
  "training": false,
  "connections": [{"ref": "2", "line_id": null, "size": null, "class_code": null}],
  "class_sources": {},
  "controls_in_scope": true,
  "control_source": null,
  "physical_changes": []
}
```

Use a class code as a key and the observed source document and revision as its value in `class_sources`. Each member of `physical_changes` needs `ref`, `kind`, `item` and `basis`. The item states the tag or change and its sheet location. Use one of isolation, drain, vent, bypass, reducer, strainer, instrument, signal, trap, class_break, line_tag or other_piping. A key and a class name alone do not prove compatibility. Check drawings visually. A partial set of project documents can still support specific changes.

The independent [P02 drafting exercise](../examples/p02_training/BASIS.md) supplies a fictional basis. It remains separate from any approved project data.

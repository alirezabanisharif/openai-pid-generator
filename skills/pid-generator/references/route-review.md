# Checking a connection schedule

Read the source schedule separately from the model. For each register row copy the source reference, source equipment or boundary, destination, and ordered valve tags. Do not generate the reference data by reading the output to be checked.

Use `from pid_sheet import ScheduleRef, ReviewID`. For a known schedule key and an unknown project line number, pass `tag=ScheduleRef("5")` to a main `pipe` or `run`. A REF label identifies the schedule entry. The line number stays blank in the model and the LN-01 check remains open even on a short labelled path. For a symbol without an agreed tag, pass `ReviewID("R1")` as the loop argument of an instrument. The drawing shows a purple local identifier and the model has a review_id and null tag and loop. Explain these IDs on the drawing. Use the actual project format for confirmed line and instrument tags.

A minimal register.json for the schedule-only check looks like this.

```json
{
  "connections": [
    {"ref": "5", "source": "P-102", "destination": "C-101", "valves": ["NRV-02", "HV-04"]}
  ],
  "boundary_names": {"FEED": "Feed boundary"}
}
```

Run `python scripts/route_check.py register.json first_model.json second_model.json` with all and only the sheets in scope. Use the off-page text convention `DESTINATION / reference` at a sheet exit and `SOURCE / reference` at the matching entry. Set each continuation's dwg field to its companion drawing number. For non-utility external boundaries use the dwg value `BOUNDARY`, or list specific values in the register array `external_drawings`. A missing companion sheet must fail the check.

This mode checks directed, unbranched main pieces with one cross-reference each, either on a single sheet or split at one matched pair of connectors. It compares endpoint names, connector direction, incoming and outgoing drawing references and valve order. Minor branches, instrument leads, physical symbol gaps, valve body direction on the plotted sheet, hydraulic conditions and control logic require separate review. For a network with tees, unreferenced main pieces, multiple continuations, reducers or class breaks, split it into verifiable segments or state that the automated comparison cannot cover the full route. Never remove branches to pass the check.

Treat discrepancies as review items. Resolve alternative baselines with the project owner. Report the scope of the evidence, the requested level, the actual drawing level, the held schedule cells, skipped checks and any open findings.

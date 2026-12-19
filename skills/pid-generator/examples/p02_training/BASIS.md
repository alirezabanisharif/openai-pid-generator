# P02 drafting exercise

This is a fixed test case for comparing two drawing levels. All project holds 01 through 07 remain open. Training issue C01 and D01 are separate from PID-500-001 P02. Keep the source PDF unchanged. The test data do not establish design, material, pressure or safety requirements.

## Source and assumptions

The 15 schedule keys, endpoints, 7 equipment tags and 11 provisional HV and NRV tags are transcribed from the P02 schedule. The packaged drawing uses a two-sheet split, with overhead going to sheet 2 on key 3 and reflux returning to sheet 1 on key 5. P-101, P-102 and P-103 remain single pumps. Key 6 runs directly from V-101 to the boundary. Key 7 retains the net balance reference. Gross circulation and boil-up are unresolved.

The drawing data below are fictional. They are for this exercise alone.

| File | How the engine uses it |
|---|---|
| lines.csv | Source schedule mapping plus illustrative line numbers, nominal sizes in inches and class codes. A-G are connection references. |
| classes.csv | Four test classes used to check allowed commodity and size combinations and valve symbols. No material specification or pressure-temperature rating is provided. |
| loops.csv | Six sample control chains. Measurement and controlled_ref identify the source and outlet of each chain. FC and FO are symbol examples with no project authority. |

## Drawing legend and test scope

- C01 draws the process path, named valves, field transmitters, three pump discharge pressure indicators, two level gauges and six control valves. The additional cooling water supply valve, motor symbols and schematic equipment connections are assumptions for this exercise.
- D01 adds two station block valves, one 3/4-inch drain and one valved bypass at each control valve. Each pump gets a temporary suction strainer and casing vent and drain symbols. The drain destination is open. A trap with two isolation valves is added on G. None of these details has been approved for the project.
- Solid lines indicate piping. A dot marks a junction. Broken lines with arrows indicate assumed signals. A gap at a crossing is not a connection. A circle indicates a field instrument and a circle in a square denotes a shared control function. The two LIC-0104 symbols represent one function. A boxed arrow points across a sheet boundary.
- The E-102 symbol represents a kettle service schematically. Trays, nozzle positions and level taps have no dimensional meaning. No shutdown, relief device, protective action, duty, material, setpoint or pressure rating is approved by this exercise.
- The drawing engine uses fixed coordinates for this topology. The CSVs are supporting data for a repeatable example. They are not a general project importer.

## Run inside the skill directory

```text
python -m pip install -r requirements.txt
python scripts/generate.py p02-training --level conceptual --out training/C01
python scripts/generate.py p02-training --level detailed --out training/D01
```

Open the D01 PDF and follow FT-0101 through FIC-0101 to FV-0101 on sheet 1. Compare the station with C01. Inspect all remaining findings in the per-sheet Markdown reports. The package check verifies continuity, signal chains, source valve order and the actual bypass and drain branches.

## Chat prompt

> Run the bundled P02 training exercise at the detailed level using the fictional test data only. Keep all seven real project holds open. Run the drawing engine and verify the 15 connections, 11 source valves, six signal chains and six valved bypasses. Return the two drawing sheets as vector PDF, SVG, 300 dpi PNG, editable VSDX shapes, model JSON and review reports. Report all warnings and skipped checks. If the engine cannot run, explain the blocker without substituting a redraw.

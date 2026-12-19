# P&ID Generator for ChatGPT and Codex

Turn a process flow diagram (PFD) into a **conceptual P&ID**, develop it into a **detailed P&ID**, or **check an existing drawing** and trace each finding back to a numbered mark on the PDF.

**[Download the plugin ZIP · v1.2.0](https://github.com/alirezabanisharif/openai-pid-generator/raw/refs/heads/main/PID-Generator-OpenAI.zip)** · [Read the user manual](docs/USER_MANUAL.md) · [Download the illustrated PDF manual](https://github.com/alirezabanisharif/openai-pid-generator/raw/refs/heads/main/docs/PID-Generator-User-Manual.pdf)

## Can you spot the mistake?

[![A pressure gauge and the opening question of the 40-second P&ID Generator demo. Download the English MP4.](docs/video/preview.jpg)](https://github.com/alirezabanisharif/openai-pid-generator/raw/refs/heads/main/docs/video/PID-Generator-Demo-EN.mp4)

**[Download the 40-second demo](https://github.com/alirezabanisharif/openai-pid-generator/raw/refs/heads/main/docs/video/PID-Generator-Demo-EN.mp4)** · [English captions](https://github.com/alirezabanisharif/openai-pid-generator/raw/refs/heads/main/docs/video/PID-Generator-Demo-EN.srt) · [Original 28-second cut](https://github.com/alirezabanisharif/openai-pid-generator/raw/refs/heads/main/docs/video/PID-Generator-LinkedIn-EN.mp4)

Two gauges share a tag. Can you find both before the markup appears? At 0:16, check the pump discharge against [finding 4](docs/examples/review-findings.md). At 0:25, compare the same feed valve on the conceptual and detailed sheets. [Video chapters and credits](docs/video/README.md)

## What changed in 1.2.0

- **Trace a route across sheets.** Check the start, destination, flow direction, ordered valves and matching continuations against an independently read connection schedule. Inspect the printed arrows and symbol gaps on the plots too.
- **Keep instrument proposals visible.** A PI or LT bubble with no loop number is recorded as a visible function with an open tag. A proposed trip remains unconfirmed.
- **See what changed on the drawing.** The review distinguishes a schedule update, partial detail and a detailed draft. A stream reference such as REF 5 cannot fill a missing project line number.

[Run the route check](skills/pid-generator/references/route-review.md) · [Check the evidence for a revision](docs/USER_MANUAL.md#review-a-revision) · [Try the P02 exercise with fictional piping classes](skills/pid-generator/examples/p02_training/BASIS.md)

## One feed loop, two levels of detail

The two views below come from the same ethanol column example. Follow the line from **FT-0101** to **FV-0101**. The control loop stays the same as the piping detail changes.

![The feed flow loop on the conceptual sheet and the same loop with a detailed valve station](docs/examples/levels.png)

| | Conceptual P&ID | Detailed P&ID |
|---|---|---|
| Start with | A PFD, equipment list and control intent | The agreed concept, line list, piping classes and data sheets |
| See on the sheet | Major equipment, main lines, key valves, instruments, control loops and specified interlocks | The same process with valve stations, strainers, reducers, drains, vents, spec breaks and line tags where specified |
| Review | Trace the flow path and controls. The checker skips rules for intentionally omitted detail. | Inspect the added piping and run the applicable detailed rules for connections, tags and drafting. |
| Default appearance | Colour by service, with a legend | Black and white |
| Open the example | [Conceptual · two sheets](docs/examples/ethanol-conceptual.pdf) | [Detailed · two sheets](docs/examples/ethanol-detailed.pdf) |

For example, the conceptual check can flag a missing pump discharge check valve while allowing the control-valve station to remain simplified. The detailed check also examines the station around the control valve.

## Install and try it

1. Download **[PID-Generator-OpenAI.zip](https://github.com/alirezabanisharif/openai-pid-generator/raw/refs/heads/main/PID-Generator-OpenAI.zip)**. Keep the ZIP closed.
2. In ChatGPT, open **Plugins → Add** and choose the upload option. Select the ZIP, click **Add plugin** and follow **Install** or **Connect** if prompted.
3. In a new chat, type `@`, select **P&ID Generator** and send this prompt.

> Draw the sample flow control P&ID and export SVG and PDF.

[Open the expected PDF](docs/flow-control-pid.pdf) · [Inspect the SVG](docs/flow-control-pid.svg) · [Troubleshoot installation and exports](docs/USER_MANUAL.md#troubleshooting)

This standalone example needs Python and runs a small set of checks. Custom drawings, multi-sheet examples and full reviews need access to the bundled Python files and [dependencies](skills/pid-generator/requirements.txt).

## Check an existing P&ID

Attach a legible PDF and its legend. The reader prepares page views for tracing equipment, valves, instruments, lines and signals. Confirm uncertain readings before running the connectivity checks. A valve missed during reading can appear as a missing valve in the report.

> Review my attached P&ID. List unreadable tags and uncertain junctions first. After I confirm them, return a numbered markup PDF and a findings table with the rule, tag, page and evidence for each finding.

![Close-up of the marked separator exercise showing the pump, numbered findings and their rule IDs](docs/examples/findings.png)

**Try the training exercise.** The supplied reading of a separator and transfer pump contains six deliberate faults. The checker flagged all six, alongside other observations. The run produced **5 errors, 6 warnings and 5 information items**.

| Mark | Rule | What the report flags |
|---|---|---|
| 1 | `ID-02` | Two instruments share tag PI-0203 |
| 2 | `PR-03` | The isolation valve at PSV-0201 has no recorded lock or car-seal indication |
| 3 | `PU-01` | The reading shows no suction block valve at 40-P-0201 |
| 4 | `PU-02` | The reading shows no discharge check valve at the same pump |
| 5 | `UT-01` | The nitrogen tie-in has no recorded check valve |
| 9 | `VL-05` | The LV-0201 control-valve station lacks block valves and a bypass in the reading |

[Original training sheet](docs/examples/review-source.pdf) · [Marked PDF](docs/examples/review-markup.pdf) · [Findings table](docs/examples/review-findings.md) · [How to verify a finding](docs/USER_MANUAL.md#read-the-findings)

For a generated drawing, the engine also checks its own geometry for issues such as label collisions and records line crossings for visual inspection. A supplied PDF is checked through a [verified reading](skills/pid-generator/reader/READING.md). The exercise uses a prepared reading, so it does not measure automatic recognition accuracy.

## Follow a process across two sheets

> Create the detailed two-sheet ethanol distillation example. Check the overhead vapour and reflux connections in both directions. Export the drawings, model and review reports. List assumptions and unresolved items.

![Ethanol distillation example with the column on sheet one and the overhead system on sheet two](docs/examples/sheets.png)

- **[Sheet 1](docs/ethanol-column-pid-1.svg)** shows column C-101, reboiler E-102 and bottoms pumps P-103A/B.
- **[Sheet 2](docs/ethanol-column-pid-2.svg)** shows condenser E-101, reflux drum V-101 and reflux pumps P-102A/B.

Follow overhead vapour `12"-P-10101-A1-H` from sheet 1 to 2, then follow reflux `3"-P-10110-A1-N` back. The [sheet 1 report](docs/examples/ethanol-sheet-1-review.md) lists three crossings for visual review even though the automated checks reported zero errors and warnings.

**Explore the outputs** · [Vector PDF](docs/examples/ethanol-detailed.pdf) · [Editable Visio, sheet 1](https://github.com/alirezabanisharif/openai-pid-generator/raw/refs/heads/main/docs/examples/ethanol-sheet-1.vsdx) · [Model JSON](docs/examples/ethanol-sheet-1-model.json) · [Python source](skills/pid-generator/examples/build_ethanol_column_pid.py)

## What the drawing engine supports

- **Equipment and piping.** Columns, vessels, tanks, exchangers, pumps, equipment callouts, line identifiers, valve symbols and piping components.
- **Instrumentation.** Field and panel instruments, control functions, different signal types, loop tags and interlock references.
- **Sheet layout.** Off-page connectors, utility references, notes, open decisions, revision history and title blocks.
- **Exports.** SVG, A3 vector PDF, PNG, editable Visio shapes, a JSON model and a Markdown review for full drawing examples. The PDF review workflow produces marked pages and findings in Markdown and JSON.

[Symbol legend](docs/examples/symbol-legend.pdf) · [Flare knock-out drum example](docs/examples/flare-detailed.pdf) · [Drawing guide](skills/pid-generator/references/drawing-guide.md) · [Review rules](skills/pid-generator/references/pid-rules.md)

## Run locally

From the repository root in a Python environment, run the following commands.

```sh
python -m pip install -r skills/pid-generator/requirements.txt
python skills/pid-generator/scripts/generate.py ethanol --level conceptual --out build/conceptual
python skills/pid-generator/scripts/generate.py ethanol --level detailed --out build/detailed
python skills/pid-generator/scripts/generate.py exercise --out build/exercise
python skills/pid-generator/scripts/generate.py p02-training --level detailed --out build/training
python skills/pid-generator/tests/test_pid_rules.py
python -m unittest discover -s skills/pid-generator/tests
```

The [manual](docs/USER_MANUAL.md#run-locally) covers the other examples, output filenames and the separate workflow for a supplied PDF.

## Conventions and limits

The [rulebook](skills/pid-generator/references/pid-rules.md) draws on ANSI/ISA-5.1, ISO 10628-2 and ISO 14617 conventions. Use the project legend and client drafting requirements. Both levels produce **drafts for qualified engineering review**. A clean report does not certify compliance, confirm equipment sizing, validate safeguards or approve a drawing for construction.

Version 1.2.0 · Alireza Banisharif · [MIT license](LICENSE)

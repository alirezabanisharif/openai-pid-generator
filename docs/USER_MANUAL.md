# P&ID Generator user manual

**[Download the illustrated PDF manual](https://github.com/alirezabanisharif/openai-pid-generator/raw/refs/heads/main/docs/PID-Generator-User-Manual.pdf)** · [Get the plugin ZIP](https://github.com/alirezabanisharif/openai-pid-generator/raw/refs/heads/main/PID-Generator-OpenAI.zip) · [Project home](../README.md)

Choose the task that matches the information you have.

| I have | Start here | What I should receive |
|---|---|---|
| A new installation | [Run the pump example](#install-and-test) | An SVG and an A3 PDF |
| A process flow diagram (PFD) | [Draw a concept](#start-with-a-pfd) | A traceable process path and a list of assumptions |
| An agreed concept and line list | [Develop a detailed sheet](#develop-a-detailed-sheet) | Piping details, revision history and a review report |
| A process split over several sheets | [Check the sheet boundaries](#match-two-sheets) | A list of matched and unmatched connectors |
| A drawing someone else supplied | [Review a PDF](#check-an-existing-pdf) | A confirmed reading, numbered markup and a findings table |
| A Python environment | [Run locally](#run-locally) | Reproducible sample files and tests |

## Install and test

1. Download **[PID-Generator-OpenAI.zip](https://github.com/alirezabanisharif/openai-pid-generator/raw/refs/heads/main/PID-Generator-OpenAI.zip)** from GitHub. Keep the archive zipped for installation.
2. Open **Plugins** in ChatGPT and choose **Add**. In the upload dialog, select **Choose file** or drag in the ZIP.
3. Select **Add plugin**. Follow **Install** and **Connect** if your workspace shows those options.
4. Open a new chat. Type `@` and choose **P&ID Generator** from the list. Send the prompt below.

```text
Draw the sample flow control P&ID and export SVG and PDF.
```

![Reference pump discharge flow loop](flow-control-pid.svg)

**Check the result.** Open both files and compare them with the [reference PDF](flow-control-pid.pdf). Find pump P-101 and trace the solid process line towards the header. Follow the dashed signal from transmitter FT-101 through controller FIC-101 to valve FV-101. Both files should show drawing PID-100-001.

The standalone sample runs with Python's standard library. It checks seven pipe spans, two signal paths, tag order and SVG parsing. This test does not exercise the full engine. Use the [two-sheet example](#match-two-sheets) next to test the packaged scripts.

## Start with a PFD

Attach the source drawing with its number and revision. Add the project legend, equipment list and control narrative if available. State the battery limits and any tags that must remain unchanged.

```text
Create a conceptual P&ID from my attached PFD. Preserve its equipment and
line identifiers. Show the main flow paths, major valves and confirmed
control loops. List any missing information and mark open decisions HOLD.
Separate assumptions from supplied data. Return a vector PDF, SVG, a tag
list and the questions I need to answer before detailing.
```

Trace each inlet to its outlet. Compare the equipment tags, branch points and direction of flow against the PFD. Record each difference before you continue. Keep unknown settings, sizes and classes open.

## Develop a detailed sheet

Attach the accepted concept, line list, piping classes, instrument index and available data sheets. State which revision you are updating. Where the source documents disagree, ask for a decision before changing the connection.

```text
Develop the attached concept into a detailed P&ID using the supplied line
list and piping classes. Preserve agreed tags and add only supported piping
details. Keep unconfirmed items on HOLD. Record each change in the revision
history. Export SVG, vector PDF, PNG, editable VSDX, model JSON and the
review report. Identify which checks ran and any checks you could not run.
```

![Feed loop FV-0101 at the two drawing levels](examples/levels.png)

**Compare the example.** In [Rev A](examples/ethanol-conceptual.pdf), locate the feed control valve FV-0101 on sheet 1. In [Rev B](examples/ethanol-detailed.pdf), locate the same tag and trace the surrounding block valves, reducers, drain and bypass. Colour is a display default. The engineering difference is the extra detail and the rules applied to it. Both sheets remain review drafts.

## Review a revision

Use one approved source as the basis. If the drawings disagree about a pump suction or return path, show the alternatives separately and ask the engineer to confirm the connection. Preserve the source tags and provisional status.

> Use the attached revision and its connection schedule. Trace each path from source to destination, including both ends of each off-page connection. Compare the valve order and flow arrows. List disconnected symbols and uncertain tags. Keep missing line numbers, sizes, classes and control decisions on HOLD. Return the sheet models, vector PDF, findings, software version and the checks that ran.

| Report status | What it means |
|---|---|
| Review only | The comparison found no documented physical change. A new table alone does not add piping detail. |
| Partial detail | The drawing includes supported changes. Some of the requested basis is still missing. |
| Detailed draft for review | The recorded change and input checks are complete. An engineer still has to verify them. |

**Read the labels.** A REF label identifies a schedule row. Missing line numbers remain open under LN-01. In a review drawing, purple R1, R2 and similar bubble labels are local review references. READ-01 flags a function recorded without a loop number on an existing drawing. A visible instrument alone cannot confirm a trip.

**Check the evidence locally.** Follow the [drawing guide](../skills/pid-generator/references/drawing-guide.md) for a verified register of connection rows, class sources and changes. Use the [route guide](../skills/pid-generator/references/route-review.md) for the separate directed comparison. Replace the filenames below with the files for your drawing.

```sh
python skills/pid-generator/scripts/detail_gate.py register.json --out assessment.json
python skills/pid-generator/scripts/route_check.py routes.json sheet1_model.json sheet2_model.json
```

The route comparison supports unbranched main paths with one schedule key, including a single matched transfer between two sheets. Inspect branches, unverified readings, drawn gaps and arrowheads separately. Report comparisons that could not run.

**Try a controlled example.** The [P02 training basis](../skills/pid-generator/examples/p02_training/BASIS.md) supplies fictional line classes and loops. Compare the two versions generated below. Keep its sample values separate from project data.

```sh
python skills/pid-generator/scripts/generate.py p02-training --level conceptual --out build/training-concept
python skills/pid-generator/scripts/generate.py p02-training --level detailed --out build/training-detail
```

## Match two sheets

```text
Run the bundled two-sheet ethanol example at the detailed level. Compare
every off-page line in both directions. Return the two drawings, their
review reports and a table with line tag, origin, destination and match
status. Separate external references from missing connections.
```

![Two views from the ethanol example](examples/sheets.png)

| Line tag | From | To |
|---|---|---|
| `12"-P-10101-A1-H` | Sheet 1, column C-101 overhead | Sheet 2, condenser E-101 |
| `3"-P-10110-A1-N` | Sheet 2, reflux pump discharge | Sheet 1, column C-101 return |

Compare the full tag, arrow direction, source and destination on [sheet 1](ethanol-column-pid-1.svg) and [sheet 2](ethanol-column-pid-2.svg). The upstream feed pump P-101 is outside these two sheets. A reference to a drawing outside the supplied set remains open until that drawing is available.

The [detailed sheet 1 report](examples/ethanol-sheet-1-review.md) lists three crossings. Inspect the gaps or connection dots at those points even when the error count is zero.

## Check an existing PDF

Use a PDF with legible linework. Include the symbol legend, revision and page range. A scan may require higher resolution or close-up views around valves and intersections.

**First, confirm what is drawn.**

```text
Read the attached P&ID and its legend. Trace each line in flow order,
including untagged valves and fittings. List uncertain tags, junctions
and off-page references by sheet and location. Stop so I can confirm
those readings before you run the checks.
```

Compare the transcription with the original. Check small valve symbols, crossings, off-page arrows, repeated instrument references and any exception notes. Answer the open questions or mark the affected section unreadable.

**Then run the checks.**

```text
Use the confirmed reading to check connectivity and tags. Mark a copy of
the PDF with numbered findings. Return the report and JSON findings with
rule ID, page, equipment or line tag, and evidence. Keep unresolved reading
questions separate. Preserve the original PDF.
```

The [reader](../skills/pid-generator/reader/READING.md) prepares tiled views and builds a connection graph from a verified transcription. The checker uses this graph. A reading error can create a false warning or hide an actual omission. The supplied-PDF path does not run the drawing engine's layout checks.

## Read the findings

Open the [original training drawing](examples/review-source.pdf), [marked PDF](examples/review-markup.pdf) and [complete report](examples/review-findings.md) together. The example uses a prepared reading so you can reproduce the check.

![Numbers 3 and 4 identify two different checks around the same pump](examples/findings.png)

1. **Find cloud 4.** It is beside pump 40-P-0201. Look up row 4 in the report. Rule `PU-02` says the reading contains no check valve on the discharge.
2. **Trace the original line.** Start at the discharge nozzle and compare the valve symbols with the [legend](examples/symbol-legend.pdf). Check the next sheet if the line continues.
3. **Record the outcome.** If the symbol is visible but missing from the reading, correct the reading and rerun. If the drawing omits the symbol, log the observation for the responsible engineer. If the symbol is unclear, request a better view.
4. **Keep the evidence.** Save the source revision, confirmed reading, marked copy, report and disposition together. After a revision, rerun the same checks and compare open findings.

**Interpret the counts.** The training run reports five errors, six warnings and five information items. The six deliberate issues correspond to marks 1, 2, 3, 4, 5 and 9. Additional flags and external references account for the other entries. Numbers identify report rows. The severity label describes a software rule. Process risk requires a separate assessment.

## Choose your files

| Output | Use it for | Example |
|---|---|---|
| Vector PDF | Printing, review and markup | [Two-sheet PDF](examples/ethanol-detailed.pdf) |
| SVG | Zooming and editing vector linework | [Column sheet](ethanol-column-pid-1.svg) |
| PNG | A raster preview for a report or presentation | [Sheet 1 preview](examples/ethanol-sheet-1.png) |
| VSDX | Editing individual Visio shapes | [Download sheet 1](https://github.com/alirezabanisharif/openai-pid-generator/raw/refs/heads/main/docs/examples/ethanol-sheet-1.vsdx) |
| Model JSON | Inspecting generated tags, equipment and connections | [Sheet 1 model](examples/ethanol-sheet-1-model.json) |
| Markdown | Reviewing rule findings and crossing locations | [Sheet 1 report](examples/ethanol-sheet-1-review.md) |

Keep the Python build source with the inputs when you need to reproduce a drawing. Visio output contains editable shapes without a plant database connection. A generated model JSON and the reader's `graph.json` serve different purposes.

## Troubleshooting

| Symptom | Next step |
|---|---|
| The upload option is missing | Check whether your current workspace allows custom plugins. The local examples also run without ChatGPT. |
| The archive is rejected | Download the linked `PID-Generator-OpenAI.zip` again. Upload the intact file directly in the plugin dialog. |
| The plugin already appears in your list | Open its existing entry to manage it, then select it in a new chat. |
| The pump sample works but the detailed example fails | Ask which bundled files and Python dependencies the runtime can access. If permitted, attach the same plugin ZIP to the chat or use the local commands. |
| The response has a description but no exported files | Ask for actual execution and links to the files created. If Python cannot run, use a supported environment. |
| A reported valve is clearly visible | Correct the reading and rerun the checker. A crossed line and a connected branch may look similar. |

## Run locally

Download the [source archive](https://github.com/alirezabanisharif/openai-pid-generator/archive/refs/heads/main.zip) and extract it for local development, or use a Git checkout. Run these commands from the repository root in an isolated Python environment. ChatGPT installation uses the unopened plugin ZIP.

```sh
python -m pip install -r skills/pid-generator/requirements.txt
python skills/pid-generator/scripts/generate.py flow --out build/flow
python skills/pid-generator/scripts/generate.py ethanol --level conceptual --out build/concept
python skills/pid-generator/scripts/generate.py ethanol --level detailed --out build/detail
python skills/pid-generator/scripts/generate.py flare --level detailed --out build/flare
python skills/pid-generator/scripts/generate.py legend --out build/legend
python skills/pid-generator/scripts/generate.py exercise --out build/exercise
python skills/pid-generator/tests/test_pid_rules.py
```

The `--level` option applies to `ethanol` and `flare`. Both default to `conceptual`. In `build/exercise`, open `review_markup.pdf`, `review_check.md` and `review_check.json` to inspect the prepared reading. The separately generated `check-demo-pid_review.md` reports drawing-engine checks on the flawed training sheet, so its counts differ.

For an existing PDF, start with `python skills/pid-generator/reader/pid_read.py prepare drawing.pdf --work build/reading`. Complete and verify the per-page reading files as described in the [reading workflow](../skills/pid-generator/reader/READING.md) before the build and check steps.

## Engineering scope

The [rulebook](../skills/pid-generator/references/pid-rules.md) references ANSI/ISA-5.1, ISO 10628-2 and ISO 14617. The project legend and agreed specifications govern the drawing. A qualified engineer must assess design intent, operating conditions, sizing, materials and protective functions. Neither drawing level constitutes construction approval.

Version 1.2.0 · Alireza Banisharif · [Project home](../README.md)

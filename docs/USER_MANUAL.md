# P&ID Generator user manual

[Back to the project](../README.md) · [Download version 1.0.0](https://github.com/alirezabanisharif/openai-pid-generator/raw/refs/heads/main/PID-Generator-OpenAI.zip)

## First drawing

Download `PID-Generator-OpenAI.zip` and keep it zipped. In ChatGPT, open **Plugins → Add**, choose the upload option and select the file. Click **Add plugin** and complete any installation or connection prompt. The controls available depend on your workspace. If you already have this plugin, open its existing entry to manage it.

Type `@` in a new chat, select **P&ID Generator** and send this prompt.

> Draw the sample flow control P&ID and export SVG and PDF.

Open the two files. Trace the measurement from FT-101 to FIC-101 and the controller signal to FV-101. Compare your result with the [reference PDF](flow-control-pid.pdf). This example runs a small set of checks and does not run the full rule checker.

## Draw from a PFD

Attach your PFD, project legend, line list and control narrative if available. Ask for a conceptual sheet first. Request the detailed level once the piping items and control intent are known.

> Convert my attached PFD into a conceptual P&ID. Keep the original equipment and stream identifiers. Separate supplied values from assumptions and mark missing line classes and setpoints TBD. Include a tag list, a vector PDF and a list of open decisions.

For multi-sheet work, match the line identifiers and directions at each boundary. In the ethanol example, trace the overhead vapour from sheet 1 to sheet 2 and the reflux in the opposite direction.

![Detailed ethanol example, column and bottoms section](ethanol-column-pid-1.svg)

![Detailed ethanol example, overhead system and reflux section](ethanol-column-pid-2.svg)

## Review a drawing

> Review the attached P&ID. List unreadable tags and uncertain connections before checking them. Distinguish confirmed findings from items that need a human decision. Return an annotated copy and a review report.

Confirm the [sheet reading](../skills/pid-generator/reader/READING.md) before relying on findings. A crossing does not necessarily mean a junction. Inspect line breaks and off-page connections in the drawing. The training exercise uses a prepared reading and known errors.

## Run the examples locally

From the repository root, install the [Python dependencies](../skills/pid-generator/requirements.txt) for the full engine. Use a separate output directory for each run.

```sh
python -m pip install -r skills/pid-generator/requirements.txt
python skills/pid-generator/scripts/generate.py flow --out build/flow
python skills/pid-generator/scripts/generate.py ethanol --level detailed --out build/ethanol
python skills/pid-generator/scripts/generate.py flare --level conceptual --out build/flare
python skills/pid-generator/scripts/generate.py legend --out build/legend
python skills/pid-generator/scripts/generate.py exercise --out build/exercise
```

The `--level` option applies to `ethanol` and `flare`. Both default to `conceptual`. For a custom drawing, adapt a [Python example](../skills/pid-generator/examples) using the [drawing guide](../skills/pid-generator/references/drawing-guide.md).

## If exports are missing

The chat needs a Python runtime to generate files. If the runtime cannot access supporting scripts, attach a copy of the same ZIP to the chat if your workspace permits it, or run the commands locally. Ask for the names of the files created and the checks that actually ran.

A qualified engineer must review the drawing, assumptions and unresolved findings before further use. These drafts are unsuitable for construction or operation.

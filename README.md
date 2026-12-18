# P&ID Generator

Create and review piping and instrumentation diagrams in ChatGPT and Codex. Start with a process description, an equipment list or an existing process flow diagram.

**[Download the plugin ZIP](https://github.com/alirezabanisharif/openai-pid-generator/raw/refs/heads/main/PID-Generator-OpenAI.zip)** · [User manual](docs/USER_MANUAL.md) · [Sample A3 PDF](docs/flow-control-pid.pdf)

## Install in ChatGPT

1. Download **PID-Generator-OpenAI.zip** using the link above. Keep the ZIP closed.
2. Open **Plugins** in ChatGPT. Choose **Add** and select the option to upload a plugin.
3. Select the ZIP, click **Add plugin** and follow the installation or connection prompts shown in your workspace.
4. In a new chat, type `@`, select **P&ID Generator** and send the following request.

> Draw the sample flow control P&ID and export SVG and PDF.

![Pump discharge flow control with flow transmitter, controller and final control valve](docs/flow-control-pid.svg)

## Draw and check a two-sheet example

> Create the detailed ethanol distillation P&ID. Export both sheets as SVG and vector PDF. Check the overhead vapour and reflux connections across the two sheets. List unresolved findings and assumptions.

[Sheet 1 · Column and reboiler](docs/ethanol-column-pid-1.svg) · [Sheet 2 · Condenser and reflux](docs/ethanol-column-pid-2.svg)

The standalone pump example uses only Python's standard library. The full drawing engine needs access to the packaged scripts and [dependencies](skills/pid-generator/requirements.txt). It can produce SVG, vector PDF, PNG, editable Visio shapes, a JSON model and a Markdown review.

## Run locally

Run these commands from the repository root in a Python environment.

```sh
python -m pip install -r skills/pid-generator/requirements.txt
python skills/pid-generator/scripts/generate.py ethanol --level detailed --out build/ethanol
python skills/pid-generator/tests/test_pid_rules.py
```

See the [drawing guide](skills/pid-generator/references/drawing-guide.md), [review rules](skills/pid-generator/references/pid-rules.md) and [reading workflow](skills/pid-generator/reader/READING.md) for the assumptions behind the checks.

**For engineering review only.** The examples use ISA-5.1 and ISO 10628 conventions where applicable. Automated checks do not certify compliance, validate safeguards or approve drawings for construction.

Version 1.0.0 · Alireza Banisharif · [MIT license](LICENSE)

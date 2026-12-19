"""Run a fixed example using the package installed alongside this file."""
from pathlib import Path
import argparse
import os
import subprocess
import sys

SKILL=Path(__file__).resolve().parents[1]
JOBS={"flow":"scripts/flow_control.py", "ethanol":"examples/build_ethanol_column_pid.py",
      "p02-training":"examples/build_p02_training.py",
      "flare":"examples/build_flare_ko_drum_pid.py","legend":"examples/build_symbol_legend.py",
      "exercise":"examples/build_check_demo_pid.py"}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample",choices=list(JOBS))
    parser.add_argument("--level",choices=("conceptual","detailed"))
    parser.add_argument("--out",type=Path,required=True,help="Writable destination directory")
    args=parser.parse_args()
    if args.level and args.sample not in ("ethanol","flare","p02-training"):
        parser.error("--level applies to ethanol, flare and p02-training only")
    if args.sample=="p02-training" and not args.level:
        parser.error("Choose --level conceptual or --level detailed for this training exercise")
    output=args.out.resolve()
    output.mkdir(exist_ok=True,parents=True)
    env=dict(os.environ,PID_OUTPUT=str(output),PYTHONDONTWRITEBYTECODE="1")
    def run(file,*argv):
        subprocess.run([sys.executable,str(SKILL/file),*argv],env=env,cwd=output,check=True)
    if args.sample in ("ethanol","flare","p02-training"):
        run(JOBS[args.sample],args.level or "conceptual")
    else:
        run(JOBS[args.sample])
    if args.sample=="exercise":
        run("scripts/pid_check.py",str(SKILL/"examples/check-demo/graph.json"),"--pdf","check-demo-pid.pdf","--out","review")
        print("Training only. This exercise uses a prepared reading and intentionally contains errors.")
    print("Output directory",output)

if __name__=="__main__":
    main()

import argparse,json
from pathlib import Path
from . import run
parser=argparse.ArgumentParser(description="Replay and score image-only Sandhi decisions")
for name in ("manifest","readings","labels","out"):
    parser.add_argument("--"+name,type=Path,required=True)
parser.add_argument("--require-images",action="store_true")
parser.add_argument("--once",action="store_true")
print(json.dumps(run(**vars(parser.parse_args())),indent=2))

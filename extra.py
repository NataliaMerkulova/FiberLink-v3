"""Separate depth check on three further PHerc1667 tiles. No pooling or downloads."""
import json,argparse
from collections import Counter
from pathlib import Path
from benchmark import measure,report
def run(folder):
    total=Counter()
    for pin in json.loads(Path(__file__).with_name('extra-pins.json').read_text()):
        total.update(measure(Path(folder)/pin['tile'],pin,depths=(768,1792,2816)))
    return report(total)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder')
    print(json.dumps(run(parser.parse_args().folder),indent=2))

import hashlib
import json
import subprocess
from pathlib import Path

ROOT=Path(__file__).parent


def project():
    def read(name):
        return json.loads((ROOT/name).read_text())
    assert read('results/terminal.json')['state']=='complete'
    assert read('results/independent-check.json')['pass']
    cases=[]
    for p in sorted((ROOT/'results/cases').glob('*.json')):
        cases.append({'raw_file':str(p.relative_to(ROOT)),
            'raw_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
            'record':json.loads(p.read_text())})
    payload={'summary':read('results/summary.json'),'cases':cases,
        'source':read('SOURCE_MANIFEST.json'),'preflight':read('results/preflight.json'),
        'validation':read('results/independent-check.json'),
        'freeze_commit':subprocess.check_output(['git','rev-list','--max-parents=0','HEAD'],cwd=ROOT,text=True).strip()}
    (ROOT/'website/evidence.json').write_text(json.dumps(payload,separators=(',',':'))+'\n')
    print('Projected',len(cases),'actual cases;', (ROOT/'website/evidence.json').stat().st_size,'bytes')


if __name__=='__main__':
    project()

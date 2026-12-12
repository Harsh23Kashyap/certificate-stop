"""Independent count and CP inversion check; never loads the neural model."""
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

from scipy.stats import binom

ROOT = Path(__file__).parent


def interval(k, n, tail):
    def solve(function, increasing):
        a, b = 0.0, 1.0
        for _ in range(70):
            p = (a+b)/2
            if (function(p) < tail) == increasing:
                a = p
            else:
                b = p
        return (a+b)/2
    lo = 0.0 if k == 0 else solve(lambda p: binom.sf(k-1,n,p), True)
    hi = 1.0 if k == n else solve(lambda p: binom.cdf(k,n,p), False)
    return lo, hi


def check():
    freeze = json.loads((ROOT/'freeze.json').read_text())
    for name, expected in freeze['files'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == expected, name
    terminal = json.loads((ROOT/'results/terminal.json').read_text())
    assert terminal['state'] == 'complete'
    paths = sorted((ROOT/'results/cases').glob('*.json'))
    assert len(paths) == 32
    target = .5*(1+math.erf(1/math.sqrt(2)))
    probes = 0
    for path in paths:
        row = json.loads(path.read_text())
        assert row['index'] == freeze['cohort'][row['position']]
        counts = Counter(row['selection_predictions'])
        chosen = min(range(10), key=lambda c:(-counts[c], c))
        assert chosen == row['selected_class']
        full, stopped = row['full_predictions'], row['stopped_predictions']
        assert len(full) == 4096 and stopped == full[:len(stopped)]
        assert len(row['selection_predictions']) == 100
        assert all(isinstance(x,int) and 0<=x<10 for x in full+stopped)
        for arm, tail in [(row['stopped_looks'], .001/8),
                          ([row['matched_terminal']], .001/8),
                          (row['frontier_replay'], .001)]:
            for e in arm:
                n = e['n']; k = sum(x==chosen for x in full[:n])
                assert e['k'] == k
                lo, hi = interval(k,n,tail)
                assert abs(lo-e['lower']) < 2e-11
                assert abs(hi-e['upper']) < 2e-11
                status = 'certified' if lo>=target else 'futile' if hi<target else 'unresolved'
                assert e['status'] == status
                probes += 1
        assert row['fixed'] == row['frontier_replay'][-1]
        looks = row['stopped_looks']
        assert [e['n'] for e in looks] == [64,256,1024,4096][:len(looks)]
        assert all(e['status']=='unresolved' for e in looks[:-1])
        assert looks[-1]['n'] == len(stopped)
        assert looks[-1]['status'] != 'unresolved' or len(stopped)==4096
    report = {'pass':True,'complete_cases':32,'independent_binomial_inversions':probes,
        'all_stopped_predictions_match_full_prefix':True,
        'scope':'Count/arithmetic validation. Same scipy ecosystem but binomial tails, not beta quantiles. No independent neural implementation or finite-precision safety proof.'}
    (ROOT/'results/independent-check.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__ == '__main__':
    check()

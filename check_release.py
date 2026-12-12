"""Portable release checks; do not download or execute a model in CI."""
import hashlib
import json
import math
import subprocess
import tempfile
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).parent


def tail_probability(k,n,p,upper):
    if p==0: return float(k<=0) if upper else 1.0
    if p==1: return 1.0 if upper else float(k>=n)
    terms=range(k,n+1) if upper else range(k+1)
    return math.fsum(math.exp(math.lgamma(n+1)-math.lgamma(j+1)-math.lgamma(n-j+1)+j*math.log(p)+(n-j)*math.log1p(-p)) for j in terms)


def check():
    payload=json.loads((ROOT/'website/evidence.json').read_text())
    rows=payload['cases']
    assert len(rows)==32 and payload['validation']['pass']
    probes=0
    for item in rows:
        p=ROOT/item['raw_file']; raw=p.read_bytes()
        assert hashlib.sha256(raw).hexdigest()==item['raw_sha256']
        row=json.loads(raw);assert row==item['record']
        assert row['stopped_predictions']==row['full_predictions'][:len(row['stopped_predictions'])]
        for endpoints,tail in [(row['stopped_looks'],.001/8),([row['matched_terminal']],.001/8),(row['frontier_replay'],.001)]:
            for e in endpoints:
                k,n=e['k'],e['n']
                if k>0: assert abs(tail_probability(k,n,e['lower'],True)-tail)<2e-8
                if k<n: assert abs(tail_probability(k,n,e['upper'],False)-tail)<2e-8
                probes+=1
    summary=json.loads((ROOT/'results/summary.json').read_text())
    assert payload['summary']==summary
    correct=lambda r,e:r['selected_class']==r['label'] and e['status']=='certified'
    records=[r['record'] for r in rows]
    assert summary['stopped_correct_certificates']==sum(correct(r,r['stopped_looks'][-1]) for r in records)
    assert summary['fixed_correct_certificates']==sum(correct(r,r['fixed']) for r in records)
    saving=math.fsum(1-(100+len(r['stopped_predictions']))/4196 for r in records)/32
    assert abs(saving-summary['mean_evaluated_example_saving'])<1e-12
    assert abs(sum(int(correct(r,r['stopped_looks'][-1]))-int(correct(r,r['fixed'])) for r in records)/32-summary['correct_certificate_rate_change'])<1e-12
    html=(ROOT/'website/index.html').read_text()
    for identifier in ['ui-content','ui-toolbar','ui-edit-bar','ui-editor-modal','desk','export','retry']:
        assert f'id="{identifier}"' in html
    class InlineScripts(HTMLParser):
        def __init__(self):
            super().__init__(); self.active=False; self.current=''; self.parts=[]; self.ids=[]
        def handle_starttag(self, tag, attrs):
            attributes=dict(attrs)
            if 'id' in attributes:self.ids.append(attributes['id'])
            if tag=='script' and 'src' not in attributes:self.active=True;self.current=''
        def handle_data(self, value):
            if self.active:self.current+=value
        def handle_endtag(self, tag):
            if tag=='script' and self.active:self.parts.append(self.current);self.active=False
    parser=InlineScripts();parser.feed(html)
    assert len(parser.ids)==len(set(parser.ids)), 'Duplicate HTML IDs'
    assert len(parser.parts)==2
    with tempfile.TemporaryDirectory() as folder:
        for i,script in enumerate(parser.parts):
            path=Path(folder)/f'inline-{i}.js';path.write_text(script)
            subprocess.run(['node','--check',str(path)],check=True)
    print(f'Release pass:32 raw/projection hashes, {probes} independent stdlib binomial-tail checks, summary arithmetic')


if __name__=='__main__':
    check()

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent


def analyze():
    assert json.loads((ROOT/'results/terminal.json').read_text())['state']=='complete'
    rows = [json.loads(p.read_text()) for p in sorted((ROOT/'results/cases').glob('*.json'))]
    costs, changes = [], []
    for row in rows:
        stop = row['stopped_looks'][-1]
        correct = row['selected_class']==row['label']
        row['correct_class']=correct
        row['stopped_correct_certificate']=correct and stop['status']=='certified'
        row['fixed_correct_certificate']=correct and row['fixed']['status']=='certified'
        costs.append(1-(100+len(row['stopped_predictions']))/4196)
        changes.append(int(row['stopped_correct_certificate'])-int(row['fixed_correct_certificate']))
    costs, changes = np.array(costs).reshape(16,2).mean(1), np.array(changes).reshape(16,2).mean(1)
    rng = np.random.default_rng(20261212)
    indices = rng.integers(0,16,(10000,16))
    summary = {
        'cases':32,'unique_images':16,'sigma':.25,'requested_radius':.25,'alpha':.001,
        'mean_evaluated_example_saving':float(costs.mean()),
        'saving_image_cluster_bootstrap_95':np.quantile(costs[indices].mean(1),[.025,.975]).tolist(),
        'correct_certificate_rate_change':float(changes.mean()),
        'change_image_cluster_bootstrap_95':np.quantile(changes[indices].mean(1),[.025,.975]).tolist(),
        'stopped_correct_certificates':sum(r['stopped_correct_certificate'] for r in rows),
        'fixed_correct_certificates':sum(r['fixed_correct_certificate'] for r in rows),
        'matched_terminal_correct_certificates':sum(r['correct_class'] and r['matched_terminal']['status']=='certified' for r in rows),
        'gains':sum(r['stopped_correct_certificate'] and not r['fixed_correct_certificate'] for r in rows),
        'losses':sum(r['fixed_correct_certificate'] and not r['stopped_correct_certificate'] for r in rows),
        'wrong_class_certificates':sum(not r['correct_class'] and r['stopped_looks'][-1]['status']=='certified' for r in rows),
        'status_counts':{s:sum(r['stopped_looks'][-1]['status']==s for r in rows) for s in ['certified','futile','unresolved']},
        'actual_stopped_evaluations_including_selection':sum(100+len(r['stopped_predictions']) for r in rows),
        'actual_fixed_evaluations_including_shared_selection':32*4196,
        'actual_total_model_examples_executed':sum(100+len(r['stopped_predictions'])+4096 for r in rows),
        'stopped_seconds_excluding_selection':sum(r['stopped_seconds'] for r in rows),
        'fixed_seconds_excluding_selection':sum(r['full_seconds'] for r in rows),
        'frontier_saved_prefix_replays':[{'n':n,'correct_certificates':sum(r['correct_class'] and r['frontier_replay'][i]['status']=='certified' for r in rows)} for i,n in enumerate([64,256,1024,4096])],
        'scope':'16 hash-selected CIFAR test images, two noise replicates. Per-case ideal Gaussian confidence, not cohort-wide or real-world safety. Prefix controls are replay; stopped/full arms actually executed. No algorithmic novelty claimed.'}
    (ROOT/'results/summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    analyze()

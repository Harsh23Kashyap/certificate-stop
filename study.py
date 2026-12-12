import argparse
import copy
import hashlib
import importlib.util
import json
import platform
import time
from pathlib import Path

import numpy as np
import torch
from scipy.stats import beta, norm

ROOT = Path(__file__).parent
RESULTS = ROOT / 'results'
STAGES = (64, 256, 1024, 4096)
ALPHA = .001
SIGMA = .25
TARGET = float(norm.cdf(1.0))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + '\n')


def cohort():
    return sorted(range(10000), key=lambda i: hashlib.sha256(
        f'certificate-cost-v1:{i}'.encode()).hexdigest())[:16]


def bounds(k, n, tail):
    return (0.0 if k == 0 else float(beta.ppf(tail, k, n-k+1)),
            1.0 if k == n else float(beta.ppf(1-tail, k+1, n-k)))


def endpoint(predictions, selected, n, tail):
    k = predictions[:n].count(selected)
    lo, hi = bounds(k, n, tail)
    return {'n': n, 'k': k, 'lower': lo, 'upper': hi,
            'radius': max(0.0, float(SIGMA * norm.ppf(lo))),
            'status': 'certified' if lo >= TARGET else
                      'futile' if hi < TARGET else 'unresolved'}


def model():
    spec = importlib.util.spec_from_file_location('pinned_resnet', ROOT /
        'sources/upstream/code/archs/cifar_resnet.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    class Normalize(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.register_buffer('means', torch.tensor([.4914, .4822, .4465]).view(1,3,1,1))
            self.register_buffer('sds', torch.tensor([.2023, .1994, .2010]).view(1,3,1,1))

        def forward(self, x):
            return (x - self.means) / self.sds

    net = torch.nn.Sequential(Normalize(), module.resnet(depth=110, num_classes=10))
    checkpoint = torch.load(ROOT/'sources/checkpoint.pth.tar', map_location='cpu', weights_only=True)
    # Original normalization constants were ordinary CUDA attributes, not state tensors.
    state = checkpoint['state_dict']
    state = dict(state)
    state['0.means'] = net[0].means
    state['0.sds'] = net[0].sds
    net.load_state_dict(state, strict=True)
    return net.eval()


def dataset():
    import pickle
    import tarfile
    archive = ROOT/'sources/cifar-10-python.tar.gz'
    assert hashlib.md5(archive.read_bytes()).hexdigest() == 'c58f30108f718f92721af3b95e74349a'
    with tarfile.open(archive) as tar:
        with tar.extractfile('cifar-10-batches-py/test_batch') as f:
            batch = pickle.load(f, encoding='latin1')
    images = batch['data'].reshape(-1, 3, 32, 32).astype(np.float32)/255.0
    return torch.from_numpy(images), batch['labels']


@torch.inference_mode()
def votes(net, image, count, generator, device):
    result = []
    for offset in range(0, count, 64):
        size = min(64, count-offset)
        noise = torch.randn((size, 3, 32, 32), generator=generator) * SIGMA
        result.extend(net((image.unsqueeze(0)+noise).to(device)).argmax(1).cpu().tolist())
    if device == 'mps':
        torch.mps.synchronize()
    return result


def generator(seed):
    return torch.Generator(device='cpu').manual_seed(seed)


def verify_freeze():
    frozen = json.loads((ROOT/'freeze.json').read_text())
    assert frozen['cohort'] == cohort()
    for name, digest in frozen['files'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name
    manifest = json.loads((ROOT/'sources/acquisition-manifest.json').read_text())
    for name, digest in manifest['selected_source_sha256'].items():
        assert hashlib.sha256((ROOT/'sources/upstream'/name).read_bytes()).hexdigest() == digest
    assert hashlib.sha256((ROOT/'sources/checkpoint.pth.tar').read_bytes()).hexdigest() == manifest['checkpoint_sha256']


def preflight():
    verify_freeze()
    torch.set_num_threads(1)
    assert torch.backends.mps.is_available()
    images, _ = dataset()
    index = next(i for i in range(10000) if i not in cohort())
    cpu = model()
    gpu = copy.deepcopy(cpu).to('mps')
    sample = images[index].unsqueeze(0) + .25 * torch.randn((16,3,32,32), generator=generator(19191))
    with torch.inference_mode():
        a = cpu(sample)
        b = gpu(sample.to('mps')).cpu()
    difference = float((a-b).abs().max())
    disagreements = int((a.argmax(1) != b.argmax(1)).sum())
    started = time.monotonic()
    votes(gpu, images[index], 64, generator(19192), 'mps')
    elapsed = time.monotonic()-started
    passed = difference <= .002 and disagreements == 0
    write(RESULTS/'preflight.json', {'index_excluded_from_study': index,
        'max_absolute_logit_difference': difference, 'argmax_disagreements': disagreements,
        'timing_64_seconds': elapsed, 'gate_pass': passed,
        'torch': torch.__version__, 'platform': platform.platform()})
    assert passed, 'CPU/MPS preflight failed; no scientific collection authorized'
    print('Preflight gate passed; evidence saved', flush=True)


def run():
    verify_freeze()
    assert json.loads((RESULTS/'preflight.json').read_text())['gate_pass']
    assert json.loads((ROOT/'freeze.json').read_text())['cohort'] == cohort()
    torch.set_num_threads(1)
    images, labels = dataset()
    net = model().to('mps')
    started = time.monotonic()
    for position, index in enumerate(cohort()):
        for replicate, base in enumerate((70001,70002)):
            path = RESULTS/'cases'/f'{position:02d}-{replicate}.json'
            if path.exists():
                continue
            if time.monotonic()-started > 1800:
                write(RESULTS/'terminal.json', {'state': 'time_cap_partial', 'complete_cases': len(list((RESULTS/'cases').glob('*.json')))})
                return
            seed = base + index * 100000
            selection = votes(net, images[index], 100, generator(seed), 'mps')
            selected = int(np.bincount(selection, minlength=10).argmax())
            stream_seed = seed + 10000
            stopped, looks = [], []
            g = generator(stream_seed)
            t = time.monotonic()
            for n in STAGES:
                stopped.extend(votes(net, images[index], n-len(stopped), g, 'mps'))
                e = endpoint(stopped, selected, n, ALPHA/8)
                looks.append(e)
                if e['status'] != 'unresolved':
                    break
            stopped_seconds = time.monotonic()-t
            t = time.monotonic()
            full = votes(net, images[index], 4096, generator(stream_seed), 'mps')
            full_seconds = time.monotonic()-t
            assert stopped == full[:len(stopped)]
            write(path, {'position': position, 'index': index, 'label': labels[index],
                'replicate': replicate, 'selection_seed': seed, 'estimation_seed': stream_seed,
                'selection_predictions': selection, 'selected_class': selected,
                'stopped_predictions': stopped, 'full_predictions': full,
                'stopped_looks': looks, 'stopped_seconds': stopped_seconds,
                'full_seconds': full_seconds,
                'fixed': endpoint(full, selected, 4096, ALPHA),
                'matched_terminal': endpoint(full, selected, 4096, ALPHA/8),
                'frontier_replay': [endpoint(full, selected,n,ALPHA) for n in STAGES]})
            print(f'Saved case {position*2+replicate+1}/32', flush=True)
    write(RESULTS/'terminal.json', {'state': 'complete', 'complete_cases':32,
        'collection_seconds': time.monotonic()-started})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['preflight','run'])
    args = parser.parse_args()
    preflight() if args.mode == 'preflight' else run()

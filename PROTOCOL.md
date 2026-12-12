# When can a smoothing certificate stop early?

Prospective protocol, frozen before any model forward pass or study vote inspection.

## Question and scope

Can a simple confidence-spending stopping rule reduce noisy neural evaluations at a requested L2 radius without losing certificates compared with a fixed budget? This is a bounded diagnostic of an established sequential-testing idea, not a new robustness theorem or a claim of algorithmic novelty. The source is Cohen, Rosenfeld and Kolter, ICML2019, including its complete23-page supplement. We use their released CIFAR-10 ResNet110 checkpoint trained at sigma0.25. No training, attack, ImageNet run or paper-scale reproduction is planned.

## Frozen inputs

Pin locuslab/smoothing at78a4d949e4f627d000a78908e001f8ca66c92943. Acquire its official889MB archive and extract only models/cifar10/resnet110/noise_0.25/checkpoint.pth.tar. The acquisition manifest binds all source and checkpoint hashes. Download the official Toronto CIFAR-10 Python archive and require torchvision's published MD5c58f30108f718f92721af3b95e74349a. Do not publish images, weights, paper PDFs or unlicensed upstream source.

Choose16 of the10000 test indices by ascending SHA256 of `certificate-cost-v1:<index>`. Freeze indices before loading image labels or model outputs. Two independent noise replicates per image (seeds70001 and70002, with image-specific offsets) make32 paired cases. Image is the resampling unit, not the64K-dimensional noisy draw and not the replicate. This small sample cannot establish population or real-world safety.

## Model and compatibility

Use the unchanged upstream cifar_resnet.py ResNet110 constructor and forward pass, imported from the acquired pinned source. Load state_dict with weights_only=True on CPU; reject missing/unexpected tensors. A local wrapper replaces only CUDA-specific normalization allocation with registered device-portable buffers using exactly source CIFAR means/stds. Noise is drawn on CPU in float32, scaled by sigma0.25, added before normalization, never clipped, then moved to MPS. Use eval/inference mode and batch64 throughout (selection100 is64+36). Record package/platform versions. This is a device port, not bitwise equivalence to2019 CUDA.

## Arms and valid stopping

Independently draw100 selection votes; choose the first class with maximum count. Never reselect the class using estimation votes. Draw a separate estimation stream, maximum4096 votes, at cumulative looks64,256,1024,4096. Target radius0.25, sigma0.25, hence threshold Phi(1). Per-case total error allowance0.001, not a simultaneous guarantee over the32-case cohort.

1. Fixed source-style control: all4096 draws, one-sided Clopper-Pearson lower bound with tail0.001. Certify requested radius if L>=Phi(1). Report class correctness separately.
2. Confidence-spent stopping: at each of the4 looks use lower AND upper one-sided CP tails0.001/8. By a union bound over8 one-sided intervals, simultaneous coverage is at least1-0.001 under iid ideal Gaussian sampling. Stop certified if L>=Phi(1), or futile if U<Phi(1). Otherwise continue; terminal indecision is unresolved. Futility is not proof that the image is unsafe. Report radius sigma*Phi^-1(L) only when L>.5.
3. Matched-terminal control: all4096 draws, lower tail0.001/8. Separates repeated-check penalty from stopping.
4. Fixed-budget frontier:64,256,1024,4096, each with source-style0.001 lower tail as a separately reported policy. These are not an adaptive union-valid policy. No selecting the best frontier retrospectively as the primary baseline.

Run the stopped arm and the full stream as separate actual neural executions with reset identical CPU estimation generators; require the stopped predictions equal the full stream prefix. Selection is computed once and its100 calls charged to every arm. Save every predicted class and all stopping endpoints. Count input examples evaluated, not batched API calls. Stopped executed draws are actual measured work. Other frontier arms are retrospective replays on saved prefixes, explicitly labeled. Wall times are descriptive on this laptop, affected by execution order/warmup; no GPU speedup claim from counters alone.

## Primary and secondary outcomes

Co-primary descriptive outcomes: fractional total evaluated-example saving against fixed4096 (including selection), and change in correctly classified target certificates. Report both together; a cost decrease with coverage loss is a tradeoff, not an unqualified improvement. Report all32 paired statuses, losses/gains, wrong-class certificates, futility/unresolved counts and matched-terminal differences. Use10000 paired image-cluster bootstrap draws, seed20261212, percentile95% intervals. These are small-sample uncertainty summaries, not a theorem about unseen images. No tuning stages, radius, alpha, seeds or cohort after outcomes.

## Preflight and gates

Before study collection: one non-cohort test image (smallest unused index),16 fixed noise draws compare CPU and MPS logits/predictions; max absolute logit difference<=0.002 and zero argmax differences required. Save outcomes separately as technical preflight, never include in study. Save a64-noise MPS timing batch for feasibility only. Abort on gate failure; preserve evidence. No replacement experiment without a dated prospective amendment.

Hard collection cap30minutes from first study case, checked between cases; preserve partial terminal state, do not silently lower cohort or promote partial outcomes. No rerun for a favorable result. On technical interruption, resume only missing complete cases from frozen generators; retain partial/failed files and label resumed timing.

## Independent checks and release

A separate checker inverts binomial tail probabilities by bisection (no beta quantiles), recomputes selection/counts/stopping/frontier and all aggregates from raw predictions. Verify endpoint tails and stopped-prefix agreement, input/checkpoint/source hashes. This checks arithmetic, not an independent neural implementation or finite-precision Gaussian safety proof. Check browser projections/exports against saved results, keyboard/mobile/error recovery and finite motion. Keep manual screen-reader/contrast/performance gaps explicit. Publish only after frozen checks and report null/negative outcomes prominently. No outreach is authorized by this protocol.

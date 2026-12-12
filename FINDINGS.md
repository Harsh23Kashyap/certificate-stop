# Early stopping helps against a long budget, but not the short fixed control

The frozen 32-case study completed. Confidence-spent stopping used13,696 noisy/class-selection evaluations versus134,272 for a fixed4,096-vote arm:89.7998% fewer. Both produced22 correctly classified target certificates. All 32 paired correct-certificate indicators tie, with 0 gains and 0 losses. This is a small result on16 preselected CIFAR images with two noise replicates each, not evidence of general equivalence or real-world safety.

The stronger comparison changes the interpretation. The registered256-vote saved-prefix control also produces22 correct certificates, with a budget of11,392 evaluations including selection. That is fewer than the stopped arm's13,696. The64-vote replay produces21 correct certificates with5,248 budgeted evaluations. No advantage over the short fixed-budget frontier is established. These are saved-prefix replays on actual model predictions, not separately measured short-arm wall times.

| Policy | Evaluations including selection | Correct target certificates |
|---|---:|---:|
| Confidence-spent stopping, actually executed |13,696|22/32|
| Fixed64, saved-prefix replay |5,248|21/32|
| Fixed256, saved-prefix replay |11,392|22/32|
| Fixed1,024, saved-prefix replay |35,968|22/32|
| Fixed4,096, actually executed |134,272|22/32|
| Matched-terminal tighter confidence, saved full-stream replay |134,272|22/32|

Stopping produced23 target certificates in total, including **one for the wrong dataset class**. Eight runs stopped futile and one exhausted the budget unresolved. Stability under the smoothed classifier is not the same as classification correctness. Futility is not an adversarial example or proof that the image is unsafe.

The prospectively specified16-image cluster bootstrap gives77.5024%–96.0915% for evaluated-example savings against the long control. Correct-certificate change is0, with a degenerate[0,0] bootstrap because every observed paired indicator ties. That interval cannot establish future equivalence. All images and stages were fixed before model evaluation; no stage/radius tuning or outcome rerun occurred.

## Execution and independent evidence

Protocol/runner/checker/analyzer commit2aa6bd4 preceded the first forward pass. The official checkpoint and dataset passed acquisition hashes; CIFAR archive SHA2566d958be074577803d12ecdefd02955f39262c83c16fe9348329d7fe0b5c001ce, MD5c58f30108f718f92721af3b95e74349a. The architecture body was imported unchanged. Its CUDA-specific normalization allocation was replaced with device-portable buffers preserving values and noise-before-normalization ordering. This is a disclosed MPS port, not the original2019 environment.

One excluded image's16-draw CPU/MPS preflight had0 prediction disagreements and maximum absolute logit difference1.7881393432617188e-05, below the frozen0.002 gate. The full collection completed in28.7695seconds on this laptop. The stopped and full arms executed144,768 model inputs in total, sharing selection votes but each executing estimation. Their saved prefixes match exactly in all 32 cases. Descriptive estimation times were2.0675seconds stopped and25.8178seconds full; they exclude selection, follow a fixed order and include warmup effects. Do not call their ratio a portable hardware speedup.

Independent binomial-tail bisection verified200 endpoint pairs and all selection, stopping and saved-prefix decisions, separately from production beta quantiles. A second standard-library release checker checks endpoint tail residuals, raw/projection hashes and summary arithmetic. The actual browser export function is checked for every one of the40 reached case/look views. This is not an independent implementation of the neural model or a fully machine-verified finite-precision Gaussian guarantee.

## Useful application and limits

The evidence desk lets a reader inspect actual vote fractions, confidence intervals, stopping status and fixed-budget controls, then export the full source-bound record. It demonstrates when a scheduler stops and why a seemingly large saving can disappear against a strong shorter-budget comparator. No browser inference, paper images, model weights or dataset image pixels are redistributed. This is an established statistical construction applied in a bounded diagnostic, not a new certification theorem, new model, attack benchmark or paper-scale reproduction.

UI/publication verification is tracked separately; scientific completion does not itself establish a deployed website or complete accessibility testing. No outreach has been sent.

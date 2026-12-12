# Reading notes

Cohen, Rosenfeld and Kolter, *Certified Adversarial Robustness via Randomized Smoothing*, ICML2019. Main11pages and supplement23pages read to EOF; all18 numbered figures viewed, including the four Figure16 panels without an ordinary caption on supplementpage19.

Theorem1 certifies sigma/2*(Phi^-1(pA)-Phi^-1(pB)); the practical algorithm sets pB=1-pA, giving sigma*Phi^-1(pA). Certification selects a class using an independent small sample before estimating its probability with a larger sample. CP is one-sided: the source statsmodels call uses alpha=2*alpha, method=beta. This distinction matters when reusing confidence bounds.

The main pseudocode's second sampling call prints sigma² while source core.py passes sigma as Gaussian standard deviation. Our implementation follows the actual source and AppendixC noise distribution. Figure8's budget comparison is a projection from100000-vote proportions, explicitly explained in AppendixJ. It does not measure new low-budget evaluations. Our study therefore saves new actual predictions and keeps prefix replays distinct from executed stopped work.

Figures1/3/9–11 explain shifted Gaussian half-spaces and linear-classifier tightness. Figures4/12 explain image-resolution effects. Figures5–8 and13–16 show radius/confidence/sample/training-noise/control tradeoffs. Figures17–18 clip images for visualization; this is not permission to clip noisy inputs for certification. AppendixD addresses test-set certification corrections, separate from a single case's confidence. AppendixH reports approximate and corrected accuracy and the preprocessing mismatch across earlier baselines. These quantities must not be conflated.

The practical limitation motivating this diagnostic is inference cost. Repeated CP checks without error spending are not automatically valid. A simple Bonferroni-spent schedule can preserve an ideal per-case bound, but its more conservative endpoints can lose certificates. This is a diagnostic of that tradeoff, with a strong matched-terminal comparator. It is not presented as novel sequential statistics.

The released architecture factory, normalizer and noise sampler hardcode CUDA. We retain the pure ResNet body unchanged and disclose the device adapter. Ideal Gaussian/iid mathematics is not a full finite-precision machine certificate. No attack evaluation, new training, real-world robustness deployment, full CIFAR census or guarantee over all images is claimed.

Sources: https://proceedings.mlr.press/v97/cohen19c.html ; https://github.com/locuslab/smoothing . Archive/source hashes and precise reading coverage are retained privately in sources and will be projected into the public source manifest without redistributing third-party files.

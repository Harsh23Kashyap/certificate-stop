# Sources and redistribution

The research source is Jeremy Cohen, Elan Rosenfeld and J. Zico Kolter, *Certified Adversarial Robustness via Randomized Smoothing*, ICML2019, PMLR97:1310–1320. https://proceedings.mlr.press/v97/cohen19c.html . The original implementation and model acquisition instructions are https://github.com/locuslab/smoothing at commit 78a4d949e4f627d000a78908e001f8ca66c92943. Source hashes are recorded in SOURCE_MANIFEST.json.

The ResNet source identifies Wei Yang’s bearpaw/pytorch-classification implementation as its origin. We acquire and import the pinned architecture locally; its body is not vendored here. The original source repository has no standalone root license in the checked revision. Neither source files, checkpoint weights, paper PDFs nor their figure images are redistributed in this repository or website. The website draws its own intervals from newly collected numerical records.

CIFAR-10 is by Alex Krizhevsky, Vinod Nair and Geoffrey Hinton, https://www.cs.toronto.edu/~kriz/cifar.html . The official Python archive is acquired separately and checked against its published MD5. Test-image indices and model predictions are retained; image pixels are not published. Dataset labels and class names identify the evaluation records. The original checkpoint and this small study must not be represented as a new model or full paper reproduction.

Clopper–Pearson bounds and Bonferroni confidence spending are established statistical methods. The contribution here is a bounded, reproducible cost/coverage diagnostic and an evidence-review interface. It does not claim a new sequential-certification method or theorem. Required third-party attribution remains intact.

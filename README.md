# Certificate Stop

[Study website](https://harsh23kashyap.github.io/certificate-stop/)

A small randomized-smoothing study and an evidence desk for inspecting stopped neural-model evaluations. The frozen question is whether early stopping saves work while retaining correctly classified target certificates. All 32 cases completed and passed independent validation. Stopping saves89.8% against the long 4,096-vote control with22/32 correct certificates, but the shorter 256-vote replay gets the same22 certificates at lower budget. See FINDINGS.md for the complete strong-control comparison and uncertainty.

The prospectively frozen protocol is in PROTOCOL.md; source reading and implementation boundaries are in PAPER_NOTES.md and ATTRIBUTION.md. This is a device-adapted experiment with a released 2019 checkpoint, not a full paper reproduction, a novel theorem or a real-world safety system.

## Local reproduction

Use Python 3.11 and requirements.txt in a separate environment. Acquire the pinned source and official checkpoint identified by SOURCE_MANIFEST.json into sources/; the original source and weights are not redistributed. Place the verified official CIFAR Python archive at sources/cifar-10-python.tar.gz. The frozen source/checkpoint/config hashes must match before any forward pass.

Run `python study.py preflight`, then `python study.py run`. Do not rerun a completed collection for a preferred outcome. Run `python check_study.py`, `python analyze.py`, `python project.py`, `python check_release.py` and `node check_browser.mjs`. The first checker uses binomial-tail inversion, independent of production beta quantiles. The portable release checker also checks tail residuals using Python’s standard library. CI checks saved evidence and publication projections, not a new neural run.

Serve website/ with a local HTTP server. The interface loads saved predictions, steps through actually reached looks, compares fixed-budget controls and exports the complete selected record. The local presentation editor changes a preview only; exported scientific records come from saved evidence. No server model, uploads, email or external inference service is used by the app.

Status: scientific collection and independent checks complete; local native UI, recovery, export and numerical validation complete. Hosted publication evidence is recorded separately in the campaign tracker. Manual spoken-screen-reader, exhaustive contrast, OS reduced-motion and Lighthouse checks are not claimed.

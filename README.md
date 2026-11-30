# Robustness Quadrants

A real Waterbirds last-layer experiment and interactive application. The first sealed study and independent checker passed; its adaptive weighting extension did not beat native balanced DFR. See FINDINGS.md for every repeat and PROTOCOL.md for the design fixed before scoring.

The local website compares the four bird/background groups, all fixed head-selection repeats, assumed deployment mixtures and actual paired DFR/adaptive predictions. Native QA, public hosting and first hosted performance remain pending. No live model runs in the browser.

The five repeats share one author-released backbone. They do not reproduce the paper's full multi-backbone/multi-dataset study. DFR uses the selected released-code20retrain setting; the paper describes10. The extension is group-DRO-inspired, not a new-algorithm claim. Dataset images, checkpoint and feature arrays remain private; their identities are recorded and their original usage restrictions retained.

## Local application

Run `python website/build.py`, `python website/check_projection.py`, then serve website/dist with a static server. The browser loads one 390,516-byte JSON projection of retained results. Its mean worst-group accuracy averages repeat minima; adjusted and unweighted test accuracy remain distinct.

## Research integrity

Scientific input68a0467057b58178a0f8235eda41f69f2865cf2a and results/freeze.json precede first real-image inference. The first runner refuses overwrite. Nine authored fixtures passed before sealing. Original study, warnings and independent validation remain unchanged. Scientific reproduction requires separately acquiring the exact restricted dataset/checkpoint and installed dependencies; the original study files should be retained before any separately recorded fresh replay.

The checker reconstructs saved logits, validation choices and metrics without importing producer/vendor functions. It does not independently retrain the backbone or certify optimizer convergence. The website checker separately verifies each projected record. Source/licence details are in THIRD_PARTY_NOTICES.md. Developed by Harsh Kashyap with Codex assistance.

# Robustness Quadrants

A real Waterbirds last-layer experiment and interactive application. The first sealed study and independent checker passed; its adaptive weighting extension did not beat native balanced DFR. See FINDINGS.md for every repeat and PROTOCOL.md for the design fixed before scoring.

The local website compares the four bird/background groups, all fixed head-selection repeats, assumed deployment mixtures and actual paired DFR/adaptive predictions. Native QA, public hosting and first hosted performance remain pending. No live model runs in the browser.

The five repeats share one author-released backbone. They do not reproduce the paper's full multi-backbone/multi-dataset study. DFR uses the selected released-code20retrain setting; the paper describes10. The extension is group-DRO-inspired, not a new-algorithm claim. Dataset images, checkpoint and feature arrays remain private; their identities are recorded and their original usage restrictions retained.

## Local application

Run `python website/build.py`, `python website/check_projection.py`, then serve website/dist with a static server. The browser loads one 390,516-byte JSON projection of retained results. Its mean worst-group accuracy averages repeat minima; adjusted and unweighted test accuracy remain distinct.

## Research integrity

Scientific input68a0467057b58178a0f8235eda41f69f2865cf2a and results/freeze.json precede first real-image inference. The first runner refuses overwrite. Nine authored fixtures passed before sealing. Original study, warnings and independent validation remain unchanged. Scientific reproduction requires separately acquiring the exact restricted dataset/checkpoint and installed dependencies; the original study files should be retained before any separately recorded fresh replay.

The checker reconstructs saved logits, validation choices and metrics without importing producer/vendor functions. It does not independently retrain the backbone or certify optimizer convergence. The website checker separately verifies each projected record. Source/licence details are in THIRD_PARTY_NOTICES.md. Developed by Harsh Kashyap with Codex assistance.

## Acquire inputs and replay safely

The recorded environment is macOS with an available MPS device, Python3.14.7 and the versions in requirements-lock.txt. Other image-inference platforms have not been qualified. The Ubuntu CI job checks fixtures, pinned source, preserved identities and browser projection; it does not claim to run MPS inference or download the restricted image/model assets.

1. Install the recorded dependencies in an isolated environment with `python -m pip install -r requirements-lock.txt`.
2. Run `python scripts/check_source.py` to acquire/verify the exact selected upstream file; no upstream CLI is executed.
3. Download the pinned public archive from https://huggingface.co/datasets/pangwei/wilds-waterbirds/resolve/9df26fc8b17c3e54650b0ee634ab2d7804c638f1/waterbirds_v1.0.tar.gz to sources/data/waterbirds_v1.0.tar.gz and run `python scripts/prepare_data.py`. It verifies size and safe paths; the sealed image/metadata/archive identities are then checked by the runner.
4. Obtain the author-released Waterbirds ERM seed1final_checkpoint.pt from https://drive.google.com/file/d/1gZDj5oIEJZOo9WgPgyrELOCE_C_hh9vA/view and save it as sources/checkpoints/waterbirds-erm-seed1.pt. The required SHA256 is in data/input-identity.json. Load only with weights_only=True. Data/checkpoint usage restrictions still apply; acquisition is not permission to redistribute the original assets.
5. Run `python scripts/reproduce.py`. This delivery helper copies the original17sealed files into a new temporary workspace, reads shared acquired assets, runs actual extraction/fitting and the independent checker, and compares every five-repeat head record. It writes a new private timestamped verification log/report and preserves the first study. Its temporary runtime/timestamp fields can differ; they are not additional independent scientific repeats.

The first fresh replay passed with all five head records exactly equal. A compact verification record is in results/reproduction.json; the original first run and negative result remain the scientific result.

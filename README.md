# Robustness Quadrants

An independent Waterbirds last-layer study of spurious correlations. The first sealed run and independent checker passed. Balanced DFR improved worst-group accuracy over the original head, while two weighting procedures failed to improve on DFR across the five fixed head-selection repeats.

Website: https://harsh23kashyap.github.io/robustness-quadrants/

## What the site shows

The application compares the four bird/background groups, all five head-selection repeats, assumed deployment mixtures, and paired DFR/adaptive predictions. It uses retained results only. No model runs in the browser.

The study uses one author-released backbone and five fixed head-selection repeats. It does not reproduce the paper's full multi-backbone, multi-dataset study. DFR uses the released code's 20-retrain setting; the paper describes 10. The extension is group-DRO-inspired and is not presented as a new algorithm. Dataset images, checkpoint and feature arrays remain private, with their identities and usage restrictions recorded in the repository.

## Local application

From this folder, run `python website/build.py`, then `python website/check_projection.py`, and serve `website/dist` with a static server. The browser loads a 390,516-byte JSON projection of retained results. Mean worst-group accuracy averages the five repeat minima. Adjusted and unweighted test accuracy remain separate measures.

## Research integrity

Scientific input commit `68a0467057b58178a0f8235eda41f69f2865cf2a` and `results/freeze.json` precede the first real-image inference. The first runner refuses to overwrite its output. Nine authored fixtures passed before the seal. The original study, warnings and independent validation remain unchanged. A scientific reproduction requires separately acquiring the restricted dataset and checkpoint and installing the recorded dependencies. Preserve the first study before any separately recorded replay.

The checker reconstructs saved logits, validation choices and metrics without importing producer or vendor functions. It does not independently retrain the backbone or certify optimizer convergence. The website checker verifies each projected record. Source and license details are in `THIRD_PARTY_NOTICES.md`.

## Acquire inputs and replay safely

The recorded environment is macOS with an available MPS device, Python 3.14.7 and the versions in `requirements-lock.txt`. Other image-inference platforms have not been qualified. Ubuntu CI checks fixtures, pinned source, preserved identities and the browser projection. It does not run MPS inference or download restricted image/model assets.

1. Install the recorded dependencies in an isolated environment with `python -m pip install -r requirements-lock.txt`.
2. Run `python scripts/check_source.py` to acquire and verify the selected upstream file. The upstream CLI is not executed.
3. Download the pinned public archive from https://huggingface.co/datasets/pangwei/wilds-waterbirds/resolve/9df26fc8b17c3e54650b0ee634ab2d7804c638f1/waterbirds_v1.0.tar.gz to `sources/data/waterbirds_v1.0.tar.gz`, then run `python scripts/prepare_data.py`. It verifies size and safe paths. The runner checks the sealed image, metadata and archive identities.
4. Obtain the author-released Waterbirds ERM `seed1final_checkpoint.pt` from https://drive.google.com/file/d/1gZDj5oIEJZOo9WgPgyrELOCE_C_hh9vA/view and save it as `sources/checkpoints/waterbirds-erm-seed1.pt`. The required SHA256 is in `data/input-identity.json`. Load it only with `weights_only=True`. Acquisition does not permit redistribution of the original assets.
5. Run `python scripts/reproduce.py`. This helper copies the original 17 sealed files into a new temporary workspace, reads shared acquired assets, runs extraction and fitting plus the independent checker, and compares every five-repeat head record. It writes a new private timestamped verification log/report and preserves the first study. Temporary runtime and timestamp fields can differ. They are not additional independent scientific repeats.

The first fresh replay passed with all five head records exactly equal. A compact verification record is in `results/reproduction.json`. The original run and negative result remain the scientific result.

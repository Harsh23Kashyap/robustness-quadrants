# Balanced DFR held up; the weighting extension did not improve it

The first sealed real-data run and independent validation passed. On one author-released Waterbirds ERM backbone, balanced DFR raised worst-group accuracy substantially over the original head. Neither the all-row weighting control nor the adaptive weighting extension improved on DFR across the five fixed head-selection repeats.

These are new local measurements, not numbers copied from the paper. They use the released seed-1 backbone and the official Waterbirds validation/test split. The five repeats vary the validation partition and head-fitting randomness; they are not five independent backbone seeds or datasets.

| Method | Mean worst-group test accuracy | Mean adjusted test accuracy | Mean unweighted test accuracy |
|---|---:|---:|---:|
| Original ERM head | 68.692% | 98.008% | 90.801% |
| Native balanced DFR | 92.617% | 95.201% | 94.560% |
| Frequency-weighted control | 90.187% | 94.932% | 94.629% |
| Adaptive group weighting | 89.283% | 95.039% | 94.933% |

Adjusted accuracy weights the four measured test-group accuracies by official training group frequencies. Unweighted accuracy averages test rows, which have a different class/group mixture; it is not an equal-four-group average. Original ERM is the same fixed head in each repeat, so repeating it adds no independent evidence.

The extension missed the prospectively fixed engineering target. Its mean worst-group accuracy was 3.333 percentage points below DFR and 0.903 points below the equally informed frequency-weighted control. Its adjusted accuracy was 0.162 points below DFR. A slightly higher unweighted average therefore does not imply better worst-group robustness.

## Every fixed repeat

| Head-selection seed | DFR worst-group | Weighted worst-group | Adaptive worst-group |
|---|---:|---:|---:|
| 20261130 | 92.835% | 89.097% | 88.785% |
| 20261131 | 92.368% | 92.523% | 88.785% |
| 20261132 | 92.679% | 88.941% | 88.785% |
| 20261133 | 92.679% | 92.835% | 90.810% |
| 20261134 | 92.523% | 87.539% | 89.252% |

The weighted control beats DFR on two individual repeats but loses on the fixed-repeat mean. The adaptive extension loses on every repeat. No repeat was dropped and no best seed was substituted for the headline.

## What ran

- The actual author-linked Waterbirds ERM seed-1 checkpoint, safely loaded with weights_only=True and matched strictly to a two-class ResNet50.
- All 1,199 official validation images and 5,794 official test images, using deterministic 256×256 resize / 224×224 center crop / source ImageNet normalization. The backbone was frozen. Training images were not extracted; training metadata supplied the adjusted-average mixture.
- Exact selected function bodies from the linked extended DFR release: seven C values, native half-validation tuning, final scaler fitted to validation embeddings, 20 balanced retrains and coefficient averaging. The paper describes 10 retrains; this is the released-code 20 setting, not a bit-for-bit paper-table reproduction.
- A 35-candidate frequency-weighted control and a 35-candidate group-DRO-inspired extension. Both see the same native fit/tune assignment and use the same validation accuracy constraint. Native DFR uses only seven tuning candidates; that budget difference is visible. The first adaptive step exactly matches the balanced weighted control, checked before and during the run.

All-row weighted methods retain more fit rows than native DFR's balanced subsample, and their tuning scaler uses those fit rows. The comparison concerns the complete implemented procedures, not the isolated causal effect of adaptive weighting. Final fitting uses official validation rows only; test labels never select candidates or hyperparameters.

## Integrity and retained warnings

Scientific input commit: 68a0467057b58178a0f8235eda41f69f2865cf2a. Seventeen-file seal SHA256: bb4c078a383ddd761d4b403cca0d0978e3c35f3df80f3552a823f6a621fb4a49. Nine fixtures passed before the seal. All 11,788 extracted image files were individually hashed before inference.

The first run started 30 November 2026 at 06:38:28 UTC. Feature extraction used deterministic MPS/float32 and took 36.52 seconds; extraction and all five head-selection repeats took 49.44 seconds on this machine. These are local elapsed times, not a hardware-independent benchmark.

The independent checker imports no producer/vendor functions. It reconstructs every saved validation candidate and final test prediction from coefficients/features; confirms group measures, candidate selection, native 20-head averaging, source AST identities, scientific/asset hashes, split disjointness and all mixture sweeps. It passed on the first retained run. Result SHA256: 906f8d35924af2453db04db45a518c70cb47755442f3bc83ad83d11c9618bce7. It does not independently retrain the backbone or establish optimizer convergence.

All 507 logistic fits emitted the same two scikit-learn 1.9.1 compatibility/deprecation notices for explicit penalty='l1' and the new default l1_ratio. No convergence warning or fit exception occurred. Inspection of the installed primary implementation confirmed that explicit self.penalty='l1' is passed to _fit_liblinear; the default l1_ratio did not switch these fits to L2. Both warnings remain in the raw records. The original source and sealed inputs were not changed after observing results.

## Application and interpretation

The locally implemented Robustness Quadrants application lets a reader inspect the four bird/background groups, compare every repeat and replay assumed deployment correlations. Its aggregate under a slider is a weighted sum of measured test-group outcomes, keeping the training label prior fixed. This is a descriptive mixture scenario, not new deployment data, a causal intervention or evidence that shortcuts have been removed.

The practical result is a reproducible negative extension: the simpler native balanced procedure was stronger here despite the extension's larger tuning budget. A future study could preregister cross-fitting, different held-out group budgets or alternative regularization controls. None has run here, and this result does not establish why the extension lost.

## Boundaries and attribution

One checkpoint, one dataset and five head-selection seeds do not reproduce the paper's full multi-dataset/multi-backbone study. CUB can overlap ImageNet pretraining. Waterbirds is restricted to noncommercial research/education; original images, extracted features and checkpoint remain private. Public artifacts will contain authored code, attributed selected DFR functions, head/prediction records and measured summaries.

The central paper is Kirichenko, Izmailov and Wilson, Last Layer Re-Training is Sufficient for Robustness to Spurious Correlations, ICLR 2023 (arXiv 2204.02937v2). Source and data notices are in THIRD_PARTY_NOTICES.md. The adaptive weighting procedure is a bounded group-DRO-inspired implementation, not an invention claim. Work was developed by Harsh Kashyap with Codex assistance.

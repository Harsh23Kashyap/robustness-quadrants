# Robustness Quadrants — prospective protocol

Prepared before real-image inference. The scientific input commit and results/freeze.json establish the seal; neither acquisition nor strict checkpoint shape checks are scored results. The runner verifies every sealed file, archive/checkpoint/metadata identity and all 11,788 extracted image hashes before starting. Nine authored path, head, native-capture and independent-math fixtures pass before this seal.

## Question and scope

Can validation-aware weighting of a frozen last layer improve the minimum Waterbirds group accuracy without losing more than two percentage points of training-mixture-weighted accuracy relative to balanced DFR? The application will expose the four group outcomes and how a hypothetical deployment mixture changes the aggregate outcome.

Use the actual author-released ERM Waterbirds seed-1 ResNet50 checkpoint, SHA256 f4e7f964cb480402020b7dc384febf21c88353e253f49ffca97c5b975a7cf444. Use the original Waterbirds official split (4,795 training metadata rows, 1,199 validation images and 5,794 test images), downloaded from the author-maintained mirror identified by WILDS, revision9df26fc8b17c3e54650b0ee634ab2d7804c638f1, archive489289072bytes. Record its SHA256 after download. No synthetic feature substitution, backbone retraining or test-driven selection. One backbone seed cannot reproduce the paper's multi-backbone-seed mean/std.

Data are restricted to noncommercial research/education. Keep images, image features and checkpoint private; publish authored code, attributed selected native functions, anonymized per-row predictions/group labels, head coefficients and aggregate results. No original photos on the public page. CUB overlaps ImageNet: this study does not prove independence from pretraining images.

## Native baseline

Use exact AST bodies of dfr_on_validation_tune and dfr_on_validation_eval from the linked extended release1a25a2f509ba59e6a3b3d44a7c58a5b9372ab1a0, preserving Apache2 notices. The older repository differs in its final scaler source. Extended source fits final scaler on all validation embeddings. Retain that behavior, L1/liblinear, C=[1,.7,.3,.1,.07,.03,.01], half-validation tuning, one tuning split and20balanced final retrains averaged in coefficient space. The paper describes10retrain averages; report this released-code20setting explicitly. Capture the final model object outside unchanged function bodies for independently checked per-row predictions. No upstream CLI/provider/W&B imports or pretrained-weight downloads execute.

Original ERM head is a reference. DFR is the native baseline. Control: all-row weighted last-layer logistic regression, with five inverse-group-frequency powers [0,.5,1,1.5,2] crossed with the same sevenCvalues. Normalize sample weights to effective mass four times the smallest fit-group count, so retained extra rows do not silently multiply effective C. Extension: five multiplicative group-weight updates per C, initialized group-balanced; update weights from fit-fold group errors with eta1 and clip normalized group mass to[.05,.7]. This is a bounded group-DRO-inspired last-layer adaptation, not a claim to have invented robust weighting.

## Selection and matched information

Use five fixed head/tuning seeds20261130through20261134 on the same backbone and rows. These measure head-selection variability, not independent backbone/data replications. Each seed uses the native initial shuffle to divide official validation rows in half; all three methods share that fit/tune assignment. Feature scaling in each authored weighted fit uses only fit rows; native tuning retains its exact balanced-subset scaling. Final heads use all official validation rows and scaler fitted to those rows, never test rows. No original training images are needed beyond metadata for adjusted-average weights.

The weighted control and extension each expose35candidates to the same held-out tuning labels. Native DFR exposes7Cvalues; disclose the tuning-budget difference. Each weighted method chooses highest minimum tuning-group accuracy among candidates whose training-mixture-weighted tuning accuracy is at least native DFR minus.02. Break ties by adjusted average then earlier candidate order. If no candidate is feasible, explicitly fall back to the native DFR head. Do not remove an unfavorable seed or choose the best seed for the headline.

Final weighted control refits the selected frequency power and C on all validation rows. Final extension refits the selected number of group-weight updates and C on all validation rows. Any stochastic liblinear state is fixed per seed/candidate. Retain convergence warnings and errors rather than silently raising iterations after seeing results. Any implementation correction after sealing needs a separately recorded amendment, original failures preserved.

## Measurements and success criterion

Retain every held-out test prediction for ERM, native DFR, weighted control and adaptive extension for all five seeds; coefficients, scalers, validation candidate scores, selected IDs, fit/tune row IDs, warnings, runtime and device. Report each seed and the mean of these fixed repeats. Worst-group accuracy, group counts, uniform test accuracy and adjusted accuracy weighted by official training group frequencies are separate fields.

The extension's engineering target is at least.02mean worst-group test improvement over native DFR with adjusted-average loss no larger than.02, and no worse mean worst-group accuracy than the equally informed weighted control. Failure, ties and tradeoffs are valid outcomes. A finite five-seed head study gets no independent-data significance claim.

Deployment slider r in[.05,.25,.5,.75,.95] changes the assumed probability that background matches bird label, while keeping the official training label prior fixed. Compute outcomes by reweighting measured test-group accuracies; this is a descriptive mixture replay, not new samples, measured deployment or causal removal of shortcuts. Show per-group counts and a direct contingency view. Charts/animation must distinguish actual retained results from the explanatory drawing.

## Integrity and execution

Safe data preparation must reject traversal, symlinks, duplicate names and unexpected sizes. Freeze exact source/data/checkpoint/dependency identities plus all scientific scripts/protocol/checker/fixtures before any real feature extraction or scoring. Runner refuses to overwrite its start/result markers. A separate checker imports no producer or vendor module; it reconstructs all logits/predictions, group metrics, validation selections and mixture sweeps from the retained rows, coefficients and features, verifies split separation, native baseline/source identity and artifact hashes. Test fixtures precede sealing. Website projection has a separate record-by-record check.

## Materialized identities and execution settings

Archive SHA256395444bbd7ca02036173877d72f9e818031e577d44b79e0fda7794c5e0072cc4; metadata SHA2562f023b9dc371f6fbb82c7cb810ff0f03e19c54c8055a2e37517ae7bb56644362. data/input-identity.json and image-manifest.json retain exact counts and image checksums. Python3.14.7, torch2.15.0, torchvision0.29.2, scikit-learn1.9.1; full installed lock in requirements-lock.txt. Frozen feature extraction uses MPS,float32,batch64,zero loader workers, torch seed20261130, deterministic algorithms, RGB conversion, PIL-backed resize256×256/center224×224 and the source ImageNet normalization. No automatic CPU fallback or unrecorded post-result iteration change. Convergence/deprecation warnings are retained.

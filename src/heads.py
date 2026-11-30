"""Last-layer controls and the fixed validation-aware weighting experiment."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import warnings

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

C_VALUES = [1., .7, .3, .1, .07, .03, .01]
POWERS = [0., .5, 1., 1.5, 2.]
ROOT = Path(__file__).resolve().parents[1]


def predictions(head, features):
    return (features @ np.asarray(head['coef']) + head['intercept'] > 0).astype(np.int64)


def raw_head(model, scaler):
    coef = model.coef_[0] / scaler.scale_
    return {'coef': coef.tolist(),
            'intercept': float(model.intercept_[0] - coef @ scaler.mean_)}


def metrics(prediction, labels, groups, mixture):
    accuracy = [float((prediction[groups == g] == labels[groups == g]).mean())
                for g in range(4)]
    return {'group_accuracy': accuracy, 'worst': min(accuracy),
            'adjusted': float(np.dot(accuracy, mixture)),
            'uniform': float((prediction == labels).mean())}


def partition(groups, seed):
    order = np.arange(len(groups))
    np.random.RandomState(seed).shuffle(order)
    tune, fit = order[:len(order)//2], order[len(order)//2:]
    if any(not np.any(groups[indices] == g) for indices in [fit, tune] for g in range(4)):
        raise ValueError('Prospective tuning split omits a group')
    return fit, tune


def choose(candidates, floor):
    feasible = [row for row in candidates if row['metrics']['adjusted'] >= floor - .02]
    if not feasible:
        return None
    return max(feasible, key=lambda row: (row['metrics']['worst'], row['metrics']['adjusted'], -row['order']))


def capped_mass(values):
    values = np.asarray(values, dtype=float)
    low, high = 0., 1. / values.min()
    for _ in range(80):
        scale = (low + high) / 2
        if np.clip(scale * values, .05, .7).sum() > 1:
            high = scale
        else:
            low = scale
    return np.clip(((low+high)/2)*values, .05, .7)


def weighted_fit(features, labels, groups, c, mass, seed):
    counts = np.bincount(groups, minlength=4)
    if np.any(counts == 0):
        raise ValueError('Cannot fit a missing group')
    scaler = StandardScaler().fit(features)
    weights = mass[groups] / counts[groups] * (4 * counts.min())
    model = LogisticRegression(penalty='l1', C=c, solver='liblinear', random_state=seed)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        model.fit(scaler.transform(features), labels, sample_weight=weights)
    notices = [str(w.message) for w in caught]
    return raw_head(model, scaler), notices


def native_baseline(val_x, val_y, val_g, test_x, test_y, test_g, seed):
    spec = importlib.util.spec_from_file_location('selected_dfr', ROOT/'vendor/dfr/native.py')
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    scalers, predicted_models, fitted_heads = [], [], []

    class RecordedScaler(StandardScaler):
        def fit(self, X, y=None, sample_weight=None):
            result = super().fit(X, y, sample_weight=sample_weight)
            scalers.append(self)
            return result

    class RecordedLogistic(LogisticRegression):
        def fit(self, X, y, sample_weight=None):
            result = super().fit(X, y, sample_weight=sample_weight)
            fitted_heads.append((self.coef_.copy(), self.intercept_.copy()))
            return result

        def predict(self, X):
            result = super().predict(X)
            predicted_models.append((self, result.copy()))
            return result

    native.StandardScaler = RecordedScaler
    native.LogisticRegression = RecordedLogistic
    np.random.seed(seed)
    fit, tune = partition(val_g, seed)
    embeddings = {'val': val_x, 'test': test_x}
    labels = {'val': val_y, 'test': test_y}
    groups = {'val': val_g, 'test': test_g}
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        c = native.dfr_on_validation_tune(embeddings, labels, groups)
        tuning_scaler = scalers[-1]
        tuning = [{'c': candidate_c, 'head': raw_head(model, tuning_scaler),
                   'prediction': prediction.tolist()}
                  for candidate_c, (model, prediction) in zip(C_VALUES, predicted_models)]
        native.dfr_on_validation_eval(SimpleNamespace(save_linear_model=False), c,
                                      embeddings, labels, groups, num_retrains=20)
    final_model = predicted_models[-1][0]
    return {'c': c, 'head': raw_head(final_model, scalers[-1]), 'tuning': tuning,
            'fit': fit.tolist(), 'tune': tune.tolist(),
            'test_prediction': predicted_models[-2][1].tolist(),
            'bagged_heads': [{'coef': (coef[0]/scalers[-1].scale_).tolist(),
                              'intercept': float(intercept[0]-(coef[0]/scalers[-1].scale_)@scalers[-1].mean_)}
                             for coef,intercept in fitted_heads[7:27]],
            'warnings': [str(w.message) for w in caught]}


def weighted_candidates(features, labels, groups, tune_x, tune_y, tune_g, mixture, seed):
    controls, adaptive = [], []
    counts = np.bincount(groups, minlength=4)
    for power_index, power in enumerate(POWERS):
        mass = counts.astype(float) ** (1-power)
        mass /= mass.sum()
        for c_index, c in enumerate(C_VALUES):
            head, notices = weighted_fit(features, labels, groups, c, mass, seed+1000+c_index)
            controls.append({'id': f'power-{power_index}/c-{c_index}', 'order': len(controls),
                             'power': power, 'c': c, 'head': head, 'warnings': notices,
                             'metrics': metrics(predictions(head, tune_x), tune_y, tune_g, mixture)})
    for c_index, c in enumerate(C_VALUES):
        mass = np.full(4, .25)
        for step in range(1, 6):
            head, notices = weighted_fit(features, labels, groups, c, mass,
                                         seed+1000+c_index+(step-1)*100)
            fit_metrics = metrics(predictions(head, features), labels, groups, mixture)
            adaptive.append({'id': f'c-{c_index}/step-{step}', 'order': len(adaptive),
                             'steps': step, 'c': c, 'head': head, 'mass': mass.tolist(),
                             'warnings': notices,
                             'metrics': metrics(predictions(head, tune_x), tune_y, tune_g, mixture)})
            mass = capped_mass(mass * np.exp(1-np.array(fit_metrics['group_accuracy'])))
    return controls, adaptive


def refit(candidate, features, labels, groups, mixture, seed, adaptive=False):
    c_index = C_VALUES.index(candidate['c'])
    counts = np.bincount(groups, minlength=4)
    if adaptive:
        mass = np.full(4, .25)
        notices = []
        for step in range(candidate['steps']):
            head, caught = weighted_fit(features, labels, groups, candidate['c'], mass,
                                        seed+1000+c_index+step*100)
            notices.extend(caught)
            measured = metrics(predictions(head, features), labels, groups, mixture)
            mass = capped_mass(mass*np.exp(1-np.array(measured['group_accuracy'])))
    else:
        mass = counts.astype(float)**(1-candidate['power'])
        mass /= mass.sum()
        head, notices = weighted_fit(features, labels, groups, candidate['c'], mass, seed+1000+c_index)
    return head, notices

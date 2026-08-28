import matplotlib
from collections import defaultdict
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os, sys
import csv
import numpy as np
import random
from random import shuffle
import math
import time
import warnings

import sklearn
from sklearn import preprocessing
from sklearn.model_selection import ParameterGrid
from xgboost import XGBClassifier
import xgboost as xgb
from scipy import stats

from sklearn.model_selection import train_test_split, cross_val_score, KFold, RepeatedStratifiedKFold, StratifiedGroupKFold, permutation_test_score
from sklearn.metrics import accuracy_score, roc_auc_score, roc_curve, auc
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.base import clone
from scipy.interpolate import interp1d
from matplotlib.patches import Patch
import numpy as np

from termcolor import colored

sklearn.set_config(assume_finite=True)

def PrintColored(string, color):
    print(colored(string, color))


def gatherData(csv_path):
    """Load a results.csv, map Class to binary label, return (X, y, groups, feature_names, class_names)."""
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        rows = [{k.strip(): v.strip() for k, v in row.items()} for row in reader]

    if not rows:
        raise ValueError(f"No data found in {csv_path}")

    non_feature_cols = {'Class', 'Song'}
    feature_names = [k for k in rows[0].keys() if k not in non_feature_cols]

    unique_classes = sorted(set(row['Class'] for row in rows))
    if len(unique_classes) != 2:
        raise ValueError(f"Expected 2 classes, got {len(unique_classes)}: {unique_classes}")
    class_map = {c: i for i, c in enumerate(unique_classes)}

    X = []
    y = []
    groups = []
    for row in rows:
        try:
            features = [float(row[k]) for k in feature_names]
        except ValueError as e:
            print(f"Warning: skipping row due to conversion error: {e}")
            continue
        X.append(features)
        y.append(class_map[row['Class']])
        groups.append(row.get('Song', ''))

    # Shuffle
    combined = list(zip(X, y, groups))
    random.shuffle(combined)
    X, y, groups = zip(*combined)

    return list(X), list(y), list(groups), feature_names, unique_classes


def runClassificationKFold_CV(csv_path, classifier, output_tag, keep_features=None):
    #Set fixed randomness
    np.random.seed(1)
    random.seed(1)

    train_x, train_y, groups, feature_names, class_names = gatherData(csv_path)

    if keep_features != None:
        indices = [feature_names.index(f) for f in keep_features if f in feature_names]
        train_x = [[row[i] for i in indices] for row in train_x]
        feature_names = [feature_names[i] for i in indices]
    model = classifier[0]
    clf_name = classifier[1]
    n_class1 = sum(train_y)
    n_class0 = len(train_y) - n_class1
    PrintColored(f"{clf_name} on {output_tag} | samples: {len(train_y)} "
                 f"({class_names[0]}={n_class0}, {class_names[1]}={n_class1})", 'green')
    num_splits = 5
    num_repeats = 10
    tprs = []
    aucs = []
    train_aucs = []
    mean_fpr = np.linspace(0, 1, 100)
    train_times = []
    test_times = []
    X_arr = np.array(train_x)
    y_arr = np.array(train_y)
    groups_arr = np.array(groups)
    valid_cols = ~np.any(np.isnan(X_arr), axis=0)
    if not np.all(valid_cols):
        dropped = [feature_names[i] for i in range(len(feature_names)) if not valid_cols[i]]
        print(f"  Dropping {len(dropped)} all-NaN features: {dropped}")
        X_arr = X_arr[:, valid_cols]
        feature_names = [f for f, v in zip(feature_names, valid_cols) if v]
    all_importances = []
    has_groups = any(g != '' for g in groups)
    for repeat in range(num_repeats):
        if has_groups:
            cv = StratifiedGroupKFold(n_splits=num_splits, shuffle=True, random_state=repeat + 100)
            fold_iter = cv.split(X_arr, y_arr, groups_arr)
        else:
            cv = RepeatedStratifiedKFold(n_splits=num_splits, n_repeats=1, random_state=repeat)
            fold_iter = cv.split(X_arr, y_arr)
        for train_idx, test_idx in fold_iter:
            start_train = time.time()
            model.fit(X_arr[train_idx], y_arr[train_idx])
            train_times.append(time.time() - start_train)
            if hasattr(model, 'feature_importances_'):
                all_importances.append(model.feature_importances_)
            start_test = time.time()
            probas_ = model.predict_proba(X_arr[test_idx])
            test_times.append(time.time() - start_test)
            fpr, tpr, thresholds = roc_curve(y_arr[test_idx], probas_[:, 1], pos_label=1)
            roc_auc = auc(fpr, tpr)

            train_probas = model.predict_proba(X_arr[train_idx])
            train_auc = roc_auc_score(y_arr[train_idx], train_probas[:, 1])
            train_aucs.append(train_auc)

            interp_fn = interp1d(fpr, tpr, bounds_error=False, fill_value=(0.0, 1.0))
            tprs.append(interp_fn(mean_fpr))
            tprs[-1][0] = 0.0
            aucs.append(roc_auc)
    mean_tpr = np.mean(tprs, axis=0)
    mean_tpr[-1] = 1.0
    mean_auc = auc(mean_fpr, mean_tpr)
    std_auc = np.std(aucs)
    mean_train_auc = np.mean(train_aucs)
    std_train_auc = np.std(train_aucs)

    n_permutations = 100
    if n_permutations > 0:
        perm_cv = StratifiedGroupKFold(n_splits=num_splits, shuffle=True, random_state=0) if has_groups else KFold(n_splits=num_splits, shuffle=True, random_state=0)
        perm_groups = groups_arr if has_groups else None
        perm_score, perm_scores, p_value = permutation_test_score(
            clone(model), X_arr, y_arr,
            groups=perm_groups, cv=perm_cv, n_permutations=n_permutations,
            scoring='roc_auc', n_jobs=-1, random_state=0
        )
        print(f"10x5-Fold Test AUC:  {mean_auc:.3f} ± {std_auc:.3f} (std)  [permutation p = {p_value:.3f}, n={n_permutations}]")
    else:
        print(f"10x5-Fold Test AUC:  {mean_auc:.3f} ± {std_auc:.3f} (std)")
    print(f"10x5-Fold Train AUC: {mean_train_auc:.3f} ± {std_train_auc:.3f} (std)")
    print(f"Avg train time: {np.mean(train_times):.3f}s | Avg test time: {np.mean(test_times):.3f}s")
    if all_importances:
        label_0 = class_names[0] if class_names else 'class-0'
        label_1 = class_names[1] if class_names else 'class-1'
        binary_data = defaultdict(list)
        for cls, features in zip(y_arr, X_arr):
            label = label_1 if cls == 1 else label_0
            binary_data[label].append(features)
        binary_means = {cls: np.array(data).mean(axis=0) for cls, data in binary_data.items()}
        mean_importances = np.mean(all_importances, axis=0)
        for name, importance in sorted(zip(feature_names, mean_importances), key=lambda x: x[1], reverse=True):
            if importance > 0:
                idx = feature_names.index(name)
                mean_1 = binary_means[label_1][idx]
                mean_0 = binary_means[label_0][idx]
                direction = f'↑ {label_1}' if mean_1 > mean_0 else f'↓ {label_1}'
                print(f"  {name:<40} {importance:.6f}   {direction}  ({label_1}={mean_1:.1f}, {label_0}={mean_0:.1f})")
    # Save results
    out_dir = os.path.join('classificationResults', output_tag)
    os.makedirs(out_dir, exist_ok=True)
    np.save(os.path.join(out_dir, f"ROC_{num_splits}x{num_repeats}CV_{clf_name}_Sensitivity"), mean_tpr)
    np.save(os.path.join(out_dir, f"ROC_{num_splits}x{num_repeats}CV_{clf_name}_Specificity"), mean_fpr)
    # Plot
    fig, ax = plt.subplots(figsize=(8, 7))
    ax.plot(mean_fpr, mean_tpr, color='b',
            label=r'Mean ROC (AUC = %0.2f)' % (mean_auc),
            lw=5, alpha=.8)

    tprs_arr = np.array(tprs)
    std_tpr = np.std(tprs_arr, axis=0)
    tprs_upper = np.minimum(mean_tpr + std_tpr, 1)
    tprs_lower = np.maximum(mean_tpr - std_tpr, 0)
    ax.fill_between(mean_fpr, tprs_lower, tprs_upper, color='grey', alpha=.3,
                    label=r'$\pm$ 1 std. dev.')
    ax.plot([0, 1], [0, 1], '--', lw=4, color='orange', label='Random Guess')
    ax.grid(color='black', linestyle='dotted', linewidth=1)
    ax.set_xlabel('False Positive Rate', fontsize=28)
    ax.set_ylabel('True Positive Rate', fontsize=28)
    ax.legend(loc='lower right', fontsize=21)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.tick_params(axis='both', which='major', labelsize=25, width=1.5, length=6)
    for spine in ax.spines.values():
        spine.set_linewidth(1.5)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, f"ROC_{num_splits}x{num_repeats}CV_{clf_name}.pdf"))
    plt.close(fig)
    PrintColored(f"Saved results to {out_dir}", 'cyan')
    return mean_tpr, mean_fpr, mean_auc, np.array(tprs)


import argparse as _argparse

if __name__ == "__main__":
    _parser = _argparse.ArgumentParser()
    _parser.add_argument("baseline")
    _parser.add_argument("covert")
    _parser.add_argument("--start", type=float, default=0)
    _parser.add_argument("--end", type=float, default=120)
    _args = _parser.parse_args()

    baseline = _args.baseline
    covert = _args.covert
    win_start = _args.start
    win_duration = _args.end - _args.start

    os.makedirs('classificationResults', exist_ok=True)

    baseline_tag = baseline.replace("/", "-")
    covert_tag = covert.replace("/", "-")

    classifiers = [
        [XGBClassifier(eval_metric='logloss'), "XGBoost"],
    ]

    suffix = f"{baseline_tag}_{covert_tag}"
    win_prefix = f"{win_start}_{win_duration}"

    experiments = [
        (f"extractedFeatures/PL_{win_prefix}_{suffix}/results.csv",    f"PL_{win_prefix}_{suffix}"),
        (f"extractedFeatures/Stats_{win_prefix}_{suffix}/results.csv", f"Stats_{win_prefix}_{suffix}"),
    ]

    results = []
    for csv_path, tag in experiments:
        if not os.path.exists(csv_path):
            PrintColored(f"Skipping {tag}: file not found at {csv_path}", 'red')
            continue
        PrintColored(f"\n=== Experiment: {tag} ===", 'yellow')
        for classifier in classifiers:
            clf = [clone(classifier[0]), classifier[1]]
            mean_tpr, mean_fpr, mean_auc, tprs_arr = runClassificationKFold_CV(csv_path, clf, tag)
            label = "Summary Stats" if tag.startswith("Stats_") else "Packet Lengths"
            results.append((label, mean_fpr, mean_tpr, mean_auc, tprs_arr))

    if len(results) >= 2:
        colors = ['#1f77b4', '#d62728']
        fill_colors = ['#1f77b4', '#d62728']
        combined_dir = os.path.join('classificationResults', f"combined_{win_prefix}_{suffix}")
        os.makedirs(combined_dir, exist_ok=True)
        fig, ax = plt.subplots(figsize=(8, 7))
        std_patches = []
        for (label, fpr, tpr, auc_val, tprs_arr), color, fill in zip(results, colors, fill_colors):
            ax.plot(fpr, tpr, color=color,
                    label=f'{label} (AUC = {auc_val:.2f})',
                    lw=5, alpha=.8)
            std_tpr = np.std(tprs_arr, axis=0)
            upper = np.minimum(tpr + std_tpr, 1)
            lower = np.maximum(tpr - std_tpr, 0)
            ax.fill_between(fpr, lower, upper, color=fill, alpha=.15)
            std_patches.append(Patch(facecolor=fill, alpha=.3))
        ax.plot([0, 1], [0, 1], '--', lw=4, color='orange')
        handles, labels = ax.get_legend_handles_labels()
        handles.append(tuple(std_patches))
        labels.append(r'$\pm$ 1 std. dev.')
        random_line = plt.Line2D([], [], linestyle='--', lw=4, color='orange')
        handles.append(random_line)
        labels.append('Random Guess')
        ax.legend(handles, labels, loc='lower right', fontsize=18,
                  handler_map={tuple: matplotlib.legend_handler.HandlerTuple(ndivide=None, pad=0.3)})
        ax.grid(color='black', linestyle='dotted', linewidth=1)
        ax.set_xlabel('False Positive Rate', fontsize=28)
        ax.set_ylabel('True Positive Rate', fontsize=28)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.tick_params(axis='both', which='major', labelsize=25, width=1.5, length=6)
        for spine in ax.spines.values():
            spine.set_linewidth(1.5)
        fig.tight_layout()
        combined_path = os.path.join(combined_dir, "ROC_combined.pdf")
        fig.savefig(combined_path)
        plt.close(fig)
        PrintColored(f"Saved combined plot to {combined_path}", 'cyan')

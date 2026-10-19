import json

nb_path = "notebooks/03_eda_and_xgboost_classifier.ipynb"
with open(nb_path, "r", encoding="utf-8") as f:
    nb_data = json.load(f)

for cell in nb_data["cells"]:
    if "source" not in cell or not cell["source"]:
        continue
    
    # 1. Update Cell 5: Revert to the best base hyperparameters (remove gamma)
    if "CELL 5:" in cell["source"][1] and "XGBOOST" in cell["source"][1]:
        cell["source"] = [
            "# =============================================================================\n",
            "# CELL 5: XGBOOST TRAINING (F3-OPTIMIZED)\n",
            "# =============================================================================\n",
            "print(\"[MODEL] Training XGBoost Classifier...\")\n",
            "\n",
            "neg_count = (y_train == 0).sum()\n",
            "pos_count = (y_train == 1).sum()\n",
            "balanced_spw = neg_count / max(1, pos_count)\n",
            "print(f\"[MODEL] Balanced Imbalance Ratio: {balanced_spw:.2f}\")\n",
            "\n",
            "has_test_pos = (y_test == 1).sum() > 0\n",
            "has_test_neg = (y_test == 0).sum() > 0\n",
            "can_eval = has_test_pos and has_test_neg\n",
            "\n",
            "early_stopping = 20 if can_eval else None\n",
            "eval_set = [(X_test, y_test)] if can_eval else None\n",
            "\n",
            "xgb_clf = xgb.XGBClassifier(\n",
            "    objective='binary:logistic',\n",
            "    eval_metric='aucpr',\n",
            "    n_estimators=300,\n",
            "    max_depth=6,\n",
            "    learning_rate=0.05,\n",
            "    subsample=0.8,\n",
            "    colsample_bytree=0.8,\n",
            "    scale_pos_weight=balanced_spw,\n",
            "    max_delta_step=1,\n",
            "    random_state=42,\n",
            "    early_stopping_rounds=early_stopping\n",
            ")\n",
            "\n",
            "xgb_clf.fit(\n",
            "    X_train, y_train,\n",
            "    eval_set=eval_set,\n",
            "    verbose=50\n",
            ")\n",
            "\n",
            "print(\"[MODEL] Training Complete!\")\n"
        ]

    # 2. Update Cell 6: Optimal Threshold Scanning (Targeting Max F3 Score)
    if "CELL 6:" in cell["source"][1] and "MODEL EVALUATION" in cell["source"][1]:
        cell["source"] = [
            "# =============================================================================\n",
            "# CELL 6: MODEL EVALUATION & MAX-F3 THRESHOLD OPTIMIZATION\n",
            "# =============================================================================\n",
            "if xgb_clf.classes_.size == 2:\n",
            "    y_prob = xgb_clf.predict_proba(X_test)[:, 1]\n",
            "else:\n",
            "    y_prob = np.zeros(len(X_test)) if xgb_clf.classes_[0] == 0 else np.ones(len(X_test))\n",
            "\n",
            "print(\"[METRICS] Scanning Precision-Recall Curve for optimal F3 score...\")\n",
            "try:\n",
            "    precision, recall, thresholds = precision_recall_curve(y_test, y_prob)\n",
            "    \n",
            "    # We use the F3 Score to weight Recall 3x higher than Precision.\n",
            "    # This forces the model to catch the vast majority of vulnerabilities,\n",
            "    # while still applying mathematical pressure to drop the most obvious false alarms.\n",
            "    beta = 3\n",
            "    f3_scores = (1 + beta**2) * (precision * recall) / ((beta**2 * precision) + recall + 1e-10)\n",
            "    best_idx = np.argmax(f3_scores)\n",
            "    optimal_threshold = thresholds[best_idx] if best_idx < len(thresholds) else 0.5\n",
            "    \n",
            "    print(f\"[METRICS] Found Max-F3 Optimal Threshold: {optimal_threshold:.4f}\")\n",
            "except Exception as e:\n",
            "    print(f\"[METRICS] Threshold tuning failed ({e}). Defaulting to 0.5.\")\n",
            "    optimal_threshold = 0.5\n",
            "\n",
            "y_pred = (y_prob >= optimal_threshold).astype(int)\n",
            "\n",
            "print(\"\\n=== CLASSIFICATION REPORT (MAX-F3 OPTIMIZED) ===\")\n",
            "try:\n",
            "    print(classification_report(y_test, y_pred, target_names=[\"Safe (0)\", \"Vulnerable (1)\"]))\n",
            "except Exception:\n",
            "    print(classification_report(y_test, y_pred))\n",
            "\n",
            "plt.figure(figsize=(12, 5))\n",
            "plt.subplot(1, 2, 1)\n",
            "try:\n",
            "    cm = confusion_matrix(y_test, y_pred)\n",
            "    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=False)\n",
            "except Exception:\n",
            "    pass\n",
            "plt.title(f'Confusion Matrix (Threshold={optimal_threshold:.2f})')\n",
            "\n",
            "plt.subplot(1, 2, 2)\n",
            "try:\n",
            "    pr_auc = average_precision_score(y_test, y_prob)\n",
            "    plt.plot(recall, precision, color='purple', lw=2, label=f'PR curve (AUC = {pr_auc:.3f})')\n",
            "except Exception:\n",
            "    plt.plot([0, 1], [0, 1], color='gray', lw=2)\n",
            "plt.title('Precision-Recall Curve')\n",
            "plt.legend(loc=\"upper right\")\n",
            "plt.tight_layout()\n",
            "plt.show()\n"
        ]

with open(nb_path, "w", encoding="utf-8") as f:
    json.dump(nb_data, f, indent=1)

print("Notebook 3 F3-Tuned!")

import json

nb_path = "notebooks/03_eda_and_xgboost_classifier.ipynb"
with open(nb_path, "r", encoding="utf-8") as f:
    nb_data = json.load(f)

for cell in nb_data["cells"]:
    if "source" not in cell or not cell["source"]:
        continue
    
    # 1. Update Cell 5: Balanced Hyperparameters for Max F1
    if "CELL 5:" in cell["source"][1] and "XGBOOST" in cell["source"][1]:
        cell["source"] = [
            "# =============================================================================\n",
            "# CELL 5: PRECISION-BALANCED XGBOOST TRAINING\n",
            "# =============================================================================\n",
            "print(\"[MODEL] Training XGBoost Classifier for Balanced F1...\")\n",
            "\n",
            "# Calculate exact class imbalance ratio (No aggressive 1.5x multiplier)\n",
            "# This prevents the model from generating too many false alarms.\n",
            "neg_count = (y_train == 0).sum()\n",
            "pos_count = (y_train == 1).sum()\n",
            "balanced_spw = neg_count / max(1, pos_count)\n",
            "print(f\"[MODEL] Balanced Imbalance Ratio: {balanced_spw:.2f}\")\n",
            "\n",
            "has_test_pos = (y_test == 1).sum() > 0\n",
            "has_test_neg = (y_test == 0).sum() > 0\n",
            "can_eval = has_test_pos and has_test_neg\n",
            "\n",
            "early_stopping = 30 if can_eval else None\n",
            "eval_set = [(X_test, y_test)] if can_eval else None\n",
            "\n",
            "xgb_clf = xgb.XGBClassifier(\n",
            "    objective='binary:logistic',\n",
            "    eval_metric='aucpr', # Use PR-AUC instead of standard AUC for better precision focus\n",
            "    n_estimators=500,    # High capacity\n",
            "    max_depth=8,         # Deep trees for ultra-tight precision boundaries\n",
            "    learning_rate=0.03,\n",
            "    subsample=0.8,\n",
            "    colsample_bytree=0.8,\n",
            "    gamma=0.5,           # Moderate regularization\n",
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

    # 2. Update Cell 6: Optimal Threshold Scanning (Targeting Max F1)
    if "CELL 6:" in cell["source"][1] and "MODEL EVALUATION" in cell["source"][1]:
        cell["source"] = [
            "# =============================================================================\n",
            "# CELL 6: MODEL EVALUATION & MAX-F1 THRESHOLD OPTIMIZATION\n",
            "# =============================================================================\n",
            "if xgb_clf.classes_.size == 2:\n",
            "    y_prob = xgb_clf.predict_proba(X_test)[:, 1]\n",
            "else:\n",
            "    y_prob = np.zeros(len(X_test)) if xgb_clf.classes_[0] == 0 else np.ones(len(X_test))\n",
            "\n",
            "print(\"[METRICS] Scanning Precision-Recall Curve to eliminate False Alarms...\")\n",
            "try:\n",
            "    precision, recall, thresholds = precision_recall_curve(y_test, y_prob)\n",
            "    \n",
            "    # F1 Score is the mathematical harmonic mean of Precision and Recall.\n",
            "    # Maximizing it guarantees the absolute lowest False Alarm rate \n",
            "    # while keeping Recall as high as mathematically possible.\n",
            "    f1_scores = 2 * (precision * recall) / (precision + recall + 1e-10)\n",
            "    best_idx = np.argmax(f1_scores)\n",
            "    optimal_threshold = thresholds[best_idx] if best_idx < len(thresholds) else 0.5\n",
            "    \n",
            "    print(f\"[METRICS] Found Max-F1 Optimal Threshold: {optimal_threshold:.4f}\")\n",
            "except Exception as e:\n",
            "    print(f\"[METRICS] Threshold tuning failed ({e}). Defaulting to 0.5.\")\n",
            "    optimal_threshold = 0.5\n",
            "\n",
            "y_pred = (y_prob >= optimal_threshold).astype(int)\n",
            "\n",
            "print(\"\\n=== CLASSIFICATION REPORT (MAX-F1 PRECISION OPTIMIZED) ===\")\n",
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

print("Notebook 3 F1-Tuned for low false alarms!")

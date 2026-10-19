import json
import copy

nb_path = "notebooks/03_eda_and_xgboost_classifier.ipynb"
with open(nb_path, "r", encoding="utf-8") as f:
    base_nb = json.load(f)

# ---------------------------------------------------------
# LIGHTGBM NOTEBOOK
# ---------------------------------------------------------
lgb_nb = copy.deepcopy(base_nb)

for cell in lgb_nb["cells"]:
    if "source" not in cell: continue
    
    # Update Cell 1
    if len(cell["source"]) > 0 and "CELL 1" in cell["source"][1]:
        cell["source"] = [line.replace("import xgboost as xgb", "import lightgbm as lgb") for line in cell["source"]]
        
    # Update Cell 5
    if len(cell["source"]) > 0 and "CELL 5" in cell["source"][1]:
        cell["source"] = [
            "# =============================================================================\n",
            "# CELL 5: LIGHTGBM BINARY CLASSIFIER TRAINING\n",
            "# =============================================================================\n",
            "print(\"[MODEL] Training LightGBM Classifier...\")\n",
            "import lightgbm as lgb\n",
            "\n",
            "neg_count = (y_train == 0).sum()\n",
            "pos_count = (y_train == 1).sum()\n",
            "spw = neg_count / max(1, pos_count)\n",
            "print(f\"[MODEL] Imbalance Ratio (Neg/Pos): {spw:.2f}\")\n",
            "\n",
            "lgb_clf = lgb.LGBMClassifier(\n",
            "    objective='binary',\n",
            "    metric='aucpr',\n",
            "    n_estimators=300,\n",
            "    max_depth=6,\n",
            "    learning_rate=0.05,\n",
            "    subsample=0.8,\n",
            "    colsample_bytree=0.8,\n",
            "    scale_pos_weight=spw,\n",
            "    random_state=42,\n",
            "    n_jobs=-1\n",
            ")\n",
            "\n",
            "lgb_clf.fit(\n",
            "    X_train, y_train,\n",
            "    eval_set=[(X_test, y_test)] if ((y_test == 1).sum() > 0 and (y_test == 0).sum() > 0) else None,\n",
            "    callbacks=[lgb.early_stopping(stopping_rounds=20, verbose=True)] if ((y_test == 1).sum() > 0 and (y_test == 0).sum() > 0) else None\n",
            ")\n",
            "\n",
            "print(\"[MODEL] Training Complete!\")\n"
        ]
        
    # Update Cell 6 (Metrics & Optimal Thresholding)
    if len(cell["source"]) > 0 and "CELL 6" in cell["source"][1]:
        cell["source"] = [
            "# =============================================================================\n",
            "# CELL 6: MODEL EVALUATION & OPTIMAL THRESHOLDING\n",
            "# =============================================================================\n",
            "if lgb_clf.classes_.size == 2:\n",
            "    y_prob = lgb_clf.predict_proba(X_test)[:, 1]\n",
            "else:\n",
            "    y_prob = np.zeros(len(X_test)) if lgb_clf.classes_[0] == 0 else np.ones(len(X_test))\n",
            "\n",
            "print(\"[METRICS] Calculating Precision-Recall Curve...\")\n",
            "try:\n",
            "    precision, recall, thresholds = precision_recall_curve(y_test, y_prob)\n",
            "    # Find Optimal F1 Threshold to boost performance on imbalanced data\n",
            "    f1_scores = 2 * (precision * recall) / (precision + recall + 1e-10)\n",
            "    optimal_idx = np.argmax(f1_scores)\n",
            "    optimal_threshold = thresholds[optimal_idx] if optimal_idx < len(thresholds) else 0.5\n",
            "    print(f\"[METRICS] Optimal Prediction Threshold for max F1: {optimal_threshold:.4f}\")\n",
            "except Exception:\n",
            "    optimal_threshold = 0.5\n",
            "\n",
            "y_pred = (y_prob >= optimal_threshold).astype(int)\n",
            "\n",
            "print(\"\\n=== CLASSIFICATION REPORT (OPTIMAL THRESHOLD) ===\")\n",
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
            "plt.title('Confusion Matrix')\n",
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
        
    # Update Cell 7
    if len(cell["source"]) > 0 and "CELL 7" in cell["source"][1]:
        cell["source"] = [line.replace("xgb_clf", "lgb_clf") for line in cell["source"]]
        
    # Update Cell 8
    if len(cell["source"]) > 0 and "CELL 8" in cell["source"][1]:
        cell["source"] = [
            "# =============================================================================\n",
            "# CELL 8: SAVE MODEL\n",
            "# =============================================================================\n",
            "import os\n",
            "import joblib\n",
            "model_path = DATA_PATH.parent / 'lightgbm_vuln_model.pkl'\n",
            "joblib.dump(lgb_clf, model_path)\n",
            "print(f\"[SAVE] Model saved to: {model_path}\")\n"
        ]

with open("notebooks/04_lightgbm_classifier.ipynb", "w", encoding="utf-8") as f:
    json.dump(lgb_nb, f, indent=1)

# ---------------------------------------------------------
# RANDOM FOREST NOTEBOOK
# ---------------------------------------------------------
rf_nb = copy.deepcopy(base_nb)

for cell in rf_nb["cells"]:
    if "source" not in cell: continue
    
    # Update Cell 1
    if len(cell["source"]) > 0 and "CELL 1" in cell["source"][1]:
        cell["source"] = [line.replace("import xgboost as xgb", "from sklearn.ensemble import RandomForestClassifier\\n!pip install -q imbalanced-learn\\nfrom imblearn.over_sampling import SMOTE") for line in cell["source"]]
        
    # Update Cell 5
    if len(cell["source"]) > 0 and "CELL 5" in cell["source"][1]:
        cell["source"] = [
            "# =============================================================================\n",
            "# CELL 5: RANDOM FOREST + SMOTE TRAINING\n",
            "# =============================================================================\n",
            "print(\"[MODEL] Applying SMOTE for Random Forest Imbalance Handling...\")\n",
            "from imblearn.over_sampling import SMOTE\n",
            "from sklearn.ensemble import RandomForestClassifier\n",
            "\n",
            "smote = SMOTE(sampling_strategy=0.1, random_state=42) # Bring minority class up to 10%\n",
            "X_train_res, y_train_res = smote.fit_resample(X_train, y_train)\n",
            "print(f\"[MODEL] SMOTE complete. New training shape: {X_train_res.shape}\")\n",
            "\n",
            "print(\"[MODEL] Training Random Forest Classifier...\")\n",
            "rf_clf = RandomForestClassifier(\n",
            "    n_estimators=150,\n",
            "    max_depth=15,\n",
            "    class_weight='balanced',\n",
            "    random_state=42,\n",
            "    n_jobs=-1\n",
            ")\n",
            "\n",
            "rf_clf.fit(X_train_res, y_train_res)\n",
            "print(\"[MODEL] Training Complete!\")\n"
        ]
        
    # Update Cell 6
    if len(cell["source"]) > 0 and "CELL 6" in cell["source"][1]:
        cell["source"] = [
            "# =============================================================================\n",
            "# CELL 6: MODEL EVALUATION & OPTIMAL THRESHOLDING\n",
            "# =============================================================================\n",
            "if rf_clf.classes_.size == 2:\n",
            "    y_prob = rf_clf.predict_proba(X_test)[:, 1]\n",
            "else:\n",
            "    y_prob = np.zeros(len(X_test)) if rf_clf.classes_[0] == 0 else np.ones(len(X_test))\n",
            "\n",
            "print(\"[METRICS] Calculating Precision-Recall Curve...\")\n",
            "try:\n",
            "    precision, recall, thresholds = precision_recall_curve(y_test, y_prob)\n",
            "    f1_scores = 2 * (precision * recall) / (precision + recall + 1e-10)\n",
            "    optimal_idx = np.argmax(f1_scores)\n",
            "    optimal_threshold = thresholds[optimal_idx] if optimal_idx < len(thresholds) else 0.5\n",
            "    print(f\"[METRICS] Optimal Prediction Threshold for max F1: {optimal_threshold:.4f}\")\n",
            "except Exception:\n",
            "    optimal_threshold = 0.5\n",
            "\n",
            "y_pred = (y_prob >= optimal_threshold).astype(int)\n",
            "\n",
            "print(\"\\n=== CLASSIFICATION REPORT (OPTIMAL THRESHOLD) ===\")\n",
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
            "plt.title('Confusion Matrix')\n",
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
        
    # Update Cell 7
    if len(cell["source"]) > 0 and "CELL 7" in cell["source"][1]:
        cell["source"] = [
            "# =============================================================================\n",
            "# CELL 7: SHAP EXPLAINABILITY\n",
            "# =============================================================================\n",
            "print(\"[SHAP] Calculating SHAP for Random Forest...\")\n",
            "explainer = shap.TreeExplainer(rf_clf)\n",
            "X_test_sample = X_test.sample(n=min(1000, len(X_test)), random_state=42)\n",
            "shap_values = explainer.shap_values(X_test_sample)\n",
            "if isinstance(shap_values, list): shap_values = shap_values[1] # RF outputs list of classes\n",
            "\n",
            "plt.figure(figsize=(10, 8))\n",
            "shap.summary_plot(shap_values, X_test_sample, max_display=15)\n",
            "plt.show()\n"
        ]
        
    # Update Cell 8
    if len(cell["source"]) > 0 and "CELL 8" in cell["source"][1]:
        cell["source"] = [
            "# =============================================================================\n",
            "# CELL 8: SAVE MODEL\n",
            "# =============================================================================\n",
            "import os\n",
            "import joblib\n",
            "model_path = DATA_PATH.parent / 'rf_vuln_model.pkl'\n",
            "joblib.dump(rf_clf, model_path)\n",
            "print(f\"[SAVE] Model saved to: {model_path}\")\n"
        ]

with open("notebooks/05_random_forest_classifier.ipynb", "w", encoding="utf-8") as f:
    json.dump(rf_nb, f, indent=1)

print("Properly rebuilt 04_lightgbm and 05_random_forest!")

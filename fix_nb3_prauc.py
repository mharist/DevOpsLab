import json

nb_path = "notebooks/03_eda_and_xgboost_classifier.ipynb"

with open(nb_path, "r", encoding="utf-8") as f:
    nb_data = json.load(f)

for cell in nb_data.get("cells", []):
    if "source" in cell:
        new_source = []
        for line in cell["source"]:
            new_source.append(line)
            if "from sklearn.metrics import classification_report" in line:
                # Add precision_recall_curve
                new_source[-1] = new_source[-1].replace("roc_curve", "roc_curve, precision_recall_curve, average_precision_score")
            
            if "# 2. ROC Curve" in line:
                # Replace the ROC curve plotting with a PR curve plotting
                new_source = new_source[:-1] # remove the "# 2. ROC Curve" line
                pr_code = [
                    "# 2. Precision-Recall Curve (Crucial for Imbalanced Data)\n",
                    "plt.subplot(1, 2, 2)\n",
                    "try:\n",
                    "    precision, recall, _ = precision_recall_curve(y_test, y_prob)\n",
                    "    pr_auc = average_precision_score(y_test, y_prob)\n",
                    "    plt.plot(recall, precision, color='purple', lw=2, label=f'PR curve (AUC = {pr_auc:.3f})')\n",
                    "except Exception:\n",
                    "    plt.plot([0, 1], [0, 1], color='gray', lw=2, label='PR curve (Undefined)')\n",
                    "plt.xlabel('Recall')\n",
                    "plt.ylabel('Precision')\n",
                    "plt.title('Precision-Recall Curve (Imbalance-Aware)')\n",
                    "plt.legend(loc=\"upper right\")\n",
                    "\n"
                ]
                new_source.extend(pr_code)
                # Skip the old ROC curve code
                break
        
        if any("CELL 6:" in line for line in cell["source"]):
            # We already modified cell 6 above by breaking early.
            # Wait, breaking early removes plt.tight_layout() and plt.show()
            # Let's append them back
            new_source.extend([
                "plt.tight_layout()\n",
                "plt.show()\n"
            ])
            cell["source"] = new_source

with open(nb_path, "w", encoding="utf-8") as f:
    json.dump(nb_data, f, indent=1)

print("Notebook 3 PR-AUC metric added!")

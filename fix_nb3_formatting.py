import json
import os

nb_path = "notebooks/03_eda_and_xgboost_classifier.ipynb"

with open(nb_path, "r", encoding="utf-8") as f:
    nb_data = json.load(f)

# Fix Cell 5
for cell in nb_data.get("cells", []):
    if "source" in cell:
        new_source = []
        for line in cell["source"]:
            if "max_delta_step=1" in line:
                line = "    max_delta_step=1, # Crucial for stable updates in extreme 99% imbalance\n"
            new_source.append(line)
        cell["source"] = new_source

# Fix Cell 8
for cell in reversed(nb_data.get("cells", [])):
    if cell.get("cell_type") == "code" and cell.get("source") and len(cell["source"]) > 0 and "CELL 8" in cell["source"][1]:
        cell["source"] = [
            "# =============================================================================\n",
            "# CELL 8: SAVE TRAINED MODEL TO GOOGLE DRIVE\n",
            "# =============================================================================\n",
            "import os\n",
            "print(\"[SAVE] Saving trained XGBoost model to artifacts directory...\")\n",
            "model_path = DATA_PATH.parent / 'xgboost_vuln_model.json'\n",
            "xgb_clf.save_model(str(model_path))\n",
            "print(f\"[SAVE] Model successfully saved to: {model_path}\")\n",
            "print(\"\\n[PIPELINE COMPLETE] You can now load this model in the future without retraining.\")\n"
        ]
        break

with open(nb_path, "w", encoding="utf-8") as f:
    json.dump(nb_data, f, indent=1)

print("Notebook 3 formatting fixed!")

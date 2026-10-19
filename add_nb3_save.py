import json
import os

nb_path = "notebooks/03_eda_and_xgboost_classifier.ipynb"

with open(nb_path, "r", encoding="utf-8") as f:
    nb_data = json.load(f)

# Update Cell 5 to add max_delta_step=1
for cell in nb_data.get("cells", []):
    if "source" in cell:
        for i, line in enumerate(cell["source"]):
            if "scale_pos_weight=spw," in line:
                # Add max_delta_step right after scale_pos_weight
                cell["source"].insert(i + 1, "    max_delta_step=1, # Crucial for stable updates in extreme 99% imbalance\\n")
                break

# Append Cell 8 to save the model
save_cell = {
    "cell_type": "code",
    "execution_count": None,
    "metadata": {},
    "outputs": [],
    "source": [
        "# =============================================================================\\n",
        "# CELL 8: SAVE TRAINED MODEL TO GOOGLE DRIVE\\n",
        "# =============================================================================\\n",
        "import os\\n",
        "print(\"[SAVE] Saving trained XGBoost model to artifacts directory...\")\\n",
        "model_path = DATA_PATH.parent / 'xgboost_vuln_model.json'\\n",
        "xgb_clf.save_model(str(model_path))\\n",
        "print(f\"[SAVE] Model successfully saved to: {model_path}\")\\n",
        "print(\"\\n[PIPELINE COMPLETE] You can now load this model in the future without retraining.\")\\n"
    ]
}

nb_data["cells"].append(save_cell)

with open(nb_path, "w", encoding="utf-8") as f:
    json.dump(nb_data, f, indent=1)

print("Notebook 3 successfully updated!")

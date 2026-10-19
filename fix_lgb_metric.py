import json
import os

nb_path = "notebooks/04_lightgbm_classifier.ipynb"
with open(nb_path, "r", encoding="utf-8") as f:
    nb_data = json.load(f)

for cell in nb_data["cells"]:
    if "source" in cell:
        new_source = []
        for line in cell["source"]:
            if "metric='aucpr'," in line:
                continue # Remove this line
            if "callbacks=[lgb.early_stopping" in line:
                new_source.append("    eval_metric='auc',\n")
            new_source.append(line)
        cell["source"] = new_source

with open(nb_path, "w", encoding="utf-8") as f:
    json.dump(nb_data, f, indent=1)

print("LightGBM eval_metric fixed!")

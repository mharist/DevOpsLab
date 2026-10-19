import json
import glob

# Apply the fix to all model notebooks
notebooks = glob.glob("notebooks/*classifier.ipynb")

for nb_path in notebooks:
    with open(nb_path, "r", encoding="utf-8") as f:
        nb_data = json.load(f)
        
    for cell in nb_data["cells"]:
        if "source" in cell:
            new_source = []
            for line in cell["source"]:
                if "from sklearn.metrics import classification_report" in line:
                    if "precision_recall_curve" not in line:
                        line = line.replace("roc_curve", "roc_curve, precision_recall_curve, average_precision_score")
                new_source.append(line)
            cell["source"] = new_source
            
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb_data, f, indent=1)

print("Imports successfully fixed in all notebooks!")

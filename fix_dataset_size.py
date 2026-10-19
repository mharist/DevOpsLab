import json

nb_path = "notebooks/02_UPDATED_full_scale_extraction.ipynb"

with open(nb_path, "r", encoding="utf-8") as f:
    nb_data = json.load(f)

for cell in nb_data.get("cells", []):
    if "source" in cell:
        new_source = []
        for line in cell["source"]:
            if "TARGET_TASKS =" in line and "507045" in line:
                line = line.replace("507045", "507044")
            new_source.append(line)
        cell["source"] = new_source

with open(nb_path, "w", encoding="utf-8") as f:
    json.dump(nb_data, f, indent=1)

print("Target tasks updated to 507044!")

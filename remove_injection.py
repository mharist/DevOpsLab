import glob
import json

notebooks = glob.glob("notebooks/*.ipynb")

for nb_path in notebooks:
    with open(nb_path, "r", encoding="utf-8") as f:
        nb_data = json.load(f)

    for cell in nb_data.get("cells", []):
        if "source" in cell:
            new_source = []
            skip = False
            for line in cell["source"]:
                if "# --- ARTIFICIAL INJECTION TEST ---" in line:
                    skip = True
                
                if not skip:
                    new_source.append(line)
                    
                if skip and "# ---------------------------------" in line:
                    skip = False
            cell["source"] = new_source

    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb_data, f, indent=1)

print("Test injection removed!")

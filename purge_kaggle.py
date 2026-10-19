import os
import glob
import json
import re

notebooks = glob.glob("notebooks/*.ipynb")

for nb_path in notebooks:
    with open(nb_path, "r", encoding="utf-8") as f:
        nb_data = json.load(f)

    for cell in nb_data.get("cells", []):
        if "source" in cell:
            new_source = []
            skip_next = False
            for line in cell["source"]:
                # 1. Strip Kaggle platform detection entirely
                if "is_kaggle = " in line:
                    continue
                if 'PLATFORM  = "Kaggle" if is_kaggle else ("Colab" if is_colab else "Local")' in line:
                    line = 'PLATFORM  = "Colab" if is_colab else "Local"\n'
                
                # 2. Strip the 'if is_kaggle:' blocks
                if line.strip() == "if is_kaggle:":
                    skip_next = True
                    continue
                if skip_next and 'WORKING_DIR = Path("/kaggle/working")' in line:
                    continue
                if skip_next and line.strip() == "elif is_colab:":
                    skip_next = False
                    line = line.replace("elif is_colab:", "if is_colab:")
                
                # 3. Strip kaggle paths in notebook 3
                if "/kaggle/input/**/*.parquet" in line or "/kaggle/working/**/*.parquet" in line:
                    continue
                
                # 4. Strip leftover markdown mentions
                line = re.sub(r'(?i)kaggle', 'Colab', line)
                
                new_source.append(line)
            cell["source"] = new_source

    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb_data, f, indent=1)

# Rename the file that has kaggle in its name
old_name = "notebooks/01_kaggle_dataset_audit_and_pilot.ipynb"
new_name = "notebooks/01_colab_dataset_audit_and_pilot.ipynb"
if os.path.exists(old_name):
    os.rename(old_name, new_name)

print("PURGE COMPLETE: All traces of Kaggle removed.")

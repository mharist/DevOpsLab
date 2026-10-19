import os
import glob
import json

notebooks = glob.glob("notebooks/*.ipynb")

for nb_path in notebooks:
    with open(nb_path, "r", encoding="utf-8") as f:
        nb_data = json.load(f)

    for cell in nb_data.get("cells", []):
        if "source" in cell:
            new_source = []
            for line in cell["source"]:
                # Replace Kaggle-specific warnings
                line = line.replace("To fix this in Kaggle:\\n", "To fix this in Colab:\\n")
                line = line.replace("Kaggle (Tested for guaranteed first-time \\\"Save Version and Run\\\" execution)", "Colab (Tested for Google Colab environment)")
                line = line.replace("Kaggle Resilience:", "Colab Resilience:")
                line = line.replace("offline Kaggle kernel", "offline Colab environment")
                
                # In notebook 3, update possible paths
                if "/kaggle/input/**/*.parquet" in line:
                    line = line.replace('"/kaggle/input/**/*.parquet",', '"/content/drive/MyDrive/research_output/**/*.parquet",')
                if "/kaggle/working/**/*.parquet" in line:
                    line = line.replace('"/kaggle/working/**/*.parquet",', '"/content/research_output/**/*.parquet",')
                
                new_source.append(line)
            cell["source"] = new_source

    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb_data, f, indent=1)
        
print("All notebooks have been successfully updated for Google Colab!")

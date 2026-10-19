import json

nb_path = "notebooks/03_eda_and_xgboost_classifier.ipynb"

with open(nb_path, "r", encoding="utf-8") as f:
    nb_data = json.load(f)

for cell in nb_data.get("cells", []):
    if "source" in cell:
        new_source = []
        for line in cell["source"]:
            if "# Determine correct artifacts directory dynamically" in line:
                new_source.extend([
                    "import sys\n",
                    "import os\n",
                    "is_colab = \"google.colab\" in sys.modules or os.path.exists(\"/content\")\n",
                    "if is_colab:\n",
                    "    print(\"[PRE-FLIGHT] Colab detected. Mounting Google Drive to load artifacts...\")\n",
                    "    try:\n",
                    "        from google.colab import drive\n",
                    "        drive.mount('/content/drive')\n",
                    "    except Exception as e:\n",
                    "        print(f\"[PRE-FLIGHT] Could not mount Drive ({e}).\")\n",
                    "\n"
                ])
            new_source.append(line)
        cell["source"] = new_source

with open(nb_path, "w", encoding="utf-8") as f:
    json.dump(nb_data, f, indent=1)

print("Notebook 3 drive mount fixed!")

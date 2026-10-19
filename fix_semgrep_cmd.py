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
                if 'sys.executable, "-m", "semgrep"' in line:
                    line = line.replace('sys.executable, "-m", "semgrep"', '"semgrep"')
                if 'sys.executable, "-m", "semgrep",' in line:
                    line = line.replace('sys.executable, "-m", "semgrep",', '"semgrep",')
                
                # Also fix cell 2 caching command
                if 'sys.executable, "-m", "semgrep", ' in line:
                    line = line.replace('sys.executable, "-m", "semgrep", ', '"semgrep", ')
                
                new_source.append(line)
            cell["source"] = new_source

    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb_data, f, indent=1)

print("Semgrep command fixed!")

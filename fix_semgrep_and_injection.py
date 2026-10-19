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
            for line in cell["source"]:
                # Aggressive regex replacement for the semgrep command
                line = re.sub(r'sys\.executable,\s*"-m",\s*"semgrep"', '"semgrep"', line)
                
                # Fix the test injection logic to work on ANY first task
                if 'if current_task_idx == tasks_processed and gen_name == "human" and lang == "python":' in line:
                    line = '            if current_task_idx == tasks_processed and gen_name == "human":\n'
                
                # And force lang = python inside the injection
                if 'code_text = "import subprocess' in line:
                    line = '                lang = "python"\n' + line
                    
                new_source.append(line)
            cell["source"] = new_source

    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb_data, f, indent=1)

print("Semgrep command and test injection fixed!")

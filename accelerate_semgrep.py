import glob
import json

CELL_4_CODE = [
    "# =============================================================================\n",
    "# CELL 4: BATCH SEMGREP LABELING & HELPER FUNCTIONS\n",
    "# =============================================================================\n",
    "import hashlib\n",
    "import tempfile\n",
    "import os\n",
    "import json\n",
    "\n",
    "def hm_index_to_repo_id(hm_index: str) -> str:\n",
    "    try:\n",
    "        prefix  = hm_index[:2]\n",
    "        numeric = int(hm_index[2:])\n",
    "        bucket  = numeric // 16\n",
    "        return f\"{prefix}_repo_{bucket:05d}\"\n",
    "    except (ValueError, IndexError):\n",
    "        return \"repo_\" + hashlib.md5(hm_index.encode()).hexdigest()[:8]\n",
    "\n",
    "def run_semgrep_batch(batch_records):\n",
    "    \"\"\"Runs Semgrep ONCE on a batch of files for massive performance gains.\"\"\"\n",
    "    if not batch_records: return\n",
    "    \n",
    "    with tempfile.TemporaryDirectory() as tmpdir:\n",
    "        file_to_record = {}\n",
    "        for idx, rec in enumerate(batch_records):\n",
    "            lang = rec[\"language\"]\n",
    "            ext = \".py\" if lang == \"python\" else \".java\"\n",
    "            code = rec.get(\"code_text\", \"\")\n",
    "            \n",
    "            if lang == \"java\" and \"class \" not in code:\n",
    "                code = \"class DummyWrapper {\\n\" + code + \"\\n}\"\n",
    "                \n",
    "            fname = f\"snippet_{idx}{ext}\"\n",
    "            fpath = os.path.join(tmpdir, fname)\n",
    "            with open(fpath, \"w\", encoding=\"utf-8\") as f:\n",
    "                f.write(code)\n",
    "                \n",
    "            file_to_record[fname] = rec\n",
    "            rec.update({\n",
    "                \"vuln_binary\": 0, \"vuln_finding_count\": 0, \"vuln_cwe_top\": \"none\",\n",
    "                \"vuln_rule_ids\": \"\", \"vuln_line_start\": -1, \"vuln_line_end\": -1\n",
    "            })\n",
    "\n",
    "        cmd = [\n",
    "            \"semgrep\", \n",
    "            \"--config\", \"p/python\", \"--config\", \"p/java\", \"--config\", \"p/security-audit\",\n",
    "            \"--json\", \"--quiet\", \"--no-git-ignore\", tmpdir\n",
    "        ]\n",
    "        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=300)\n",
    "        \n",
    "        if proc.returncode in [0, 1] and proc.stdout.strip():\n",
    "            try:\n",
    "                out = json.loads(proc.stdout)\n",
    "                for finding in out.get(\"results\", []):\n",
    "                    finding_path = Path(finding[\"path\"]).name\n",
    "                    if finding_path in file_to_record:\n",
    "                        rec = file_to_record[finding_path]\n",
    "                        rec[\"vuln_binary\"] = 1\n",
    "                        rec[\"vuln_finding_count\"] = rec.get(\"vuln_finding_count\", 0) + 1\n",
    "                        if rec[\"vuln_cwe_top\"] == \"none\":\n",
    "                            cwe_list = finding.get(\"extra\", {}).get(\"metadata\", {}).get(\"cwe\", [])\n",
    "                            rec[\"vuln_cwe_top\"] = cwe_list[0] if cwe_list else \"unknown\"\n",
    "                            rec[\"vuln_rule_ids\"] = finding.get(\"check_id\", \"\")\n",
    "                            rec[\"vuln_line_start\"] = finding.get(\"start\", {}).get(\"line\", -1)\n",
    "                            rec[\"vuln_line_end\"] = finding.get(\"end\", {}).get(\"line\", -1)\n",
    "                        else:\n",
    "                            rules = rec[\"vuln_rule_ids\"].split(\",\")\n",
    "                            if len(rules) < 5 and finding.get(\"check_id\") not in rules:\n",
    "                                rec[\"vuln_rule_ids\"] += \",\" + finding.get(\"check_id\", \"\")\n",
    "            except Exception as e:\n",
    "                print(f\"[SEMGREP BATCH ERROR] JSON parse failed: {e}\")\n",
    "        elif proc.returncode not in [0, 1]:\n",
    "            print(f\"[SEMGREP BATCH ERROR] Code {proc.returncode}. {proc.stderr[:300]}\")\n"
]

def build_cell_5(is_test_run=False):
    target_tasks = "2000" if is_test_run else "507045"
    shard_size = "1000" if is_test_run else "5000"
    
    return [
        "# =============================================================================\n",
        "# CELL 5: PARALLEL EXTRACTION & BATCH SEMGREP LABELING\n",
        "# =============================================================================\n",
        "import pandas as pd\n",
        "import gc\n",
        "from datasets import load_dataset\n",
        "\n",
        "PILOT_SKIP   = 1000\n",
        f"TARGET_TASKS = {target_tasks}\n",
        f"SHARD_SIZE   = {shard_size}\n",
        "BATCH_SIZE   = 1000\n",
        "\n",
        "existing_shards = sorted(CHECKPOINTS_DIR.glob(\"shard_*.parquet\"))\n",
        "tasks_processed = 0\n",
        "if existing_shards:\n",
        "    print(f\"[CHECKPOINT] Found {len(existing_shards)} existing shards.\")\n",
        "    tasks_processed = len(existing_shards) * SHARD_SIZE\n",
        "    print(f\"[CHECKPOINT] Resuming from approximately task index {tasks_processed}.\")\n",
        "\n",
        "if tasks_processed >= TARGET_TASKS:\n",
        "    print(\"[CHECKPOINT] Target tasks already reached in checkpoints.\")\n",
        "else:\n",
        "    skip_amount = PILOT_SKIP + tasks_processed\n",
        "    print(f\"[DATASET] Streaming dataset, skipping {skip_amount} tasks...\")\n",
        "    ds_stream = load_dataset(\"OSS-forge/HumanVsAICode\", split=\"train\", streaming=True)\n",
        "    ds_iterator = iter(ds_stream.skip(skip_amount))\n",
        "\n",
        "    print(\"[EXTRACTION] Starting extraction and massive batch labeling...\")\n",
        "    records: List[Dict[str, Any]] = []\n",
        "    current_task_idx = tasks_processed\n",
        "    shard_idx = len(existing_shards) + 1\n",
        "    start_time = time.time()\n",
        "\n",
        "    for item in ds_iterator:\n",
        "        hm_idx = item[\"hm_index\"]\n",
        "        lang = \"java\" if hm_idx.startswith(\"gj\") else \"python\"\n",
        "        repo_id = hm_index_to_repo_id(hm_idx)\n",
        "        generators = {\n",
        "            \"human\":    item.get(\"human_code\", \"\") or \"\",\n",
        "            \"chatgpt\":  item.get(\"chatgpt_code\", \"\") or \"\",\n",
        "            \"deepseek\": item.get(\"dsc_code\", \"\") or \"\",\n",
        "            \"qwen\":     item.get(\"qwen_code\", \"\") or \"\",\n",
        "        }\n",
        "        for gen_name, code_text in generators.items():\n",
        "            if not isinstance(code_text, str) or not code_text.strip(): continue\n",
        "            feats = JavaFeatureExtractor.extract(code_text) if lang == \"java\" else PythonFeatureExtractor.extract(code_text)\n",
        "            feats.update({\"sample_id\": f\"{hm_idx}_{gen_name}\", \"hm_index\": hm_idx, \"generator\": gen_name, \"language\": lang, \"repo_id\": repo_id, \"code_text\": code_text})\n",
        "            records.append(feats)\n",
        "\n",
        "        current_task_idx += 1\n",
        "\n",
        "        if current_task_idx % BATCH_SIZE == 0:\n",
        "            run_semgrep_batch(records)\n",
        "            for r in records: r.pop(\"code_text\", None)\n",
        "            elapsed = time.time() - start_time\n",
        "            print(f\"[PROGRESS] Processed {current_task_idx}/{TARGET_TASKS} tasks (elapsed: {elapsed/60:.1f}m)...\")\n",
        "            \n",
        "            if current_task_idx % SHARD_SIZE == 0:\n",
        "                shard_path = CHECKPOINTS_DIR / f\"shard_{shard_idx:04d}.parquet\"\n",
        "                pd.DataFrame(records).to_parquet(shard_path, index=False)\n",
        "                print(f\"[CHECKPOINT] Saved shard {shard_idx} to {shard_path.name} ({len(records)} rows)\")\n",
        "                records = []; shard_idx += 1; gc.collect()\n",
        "\n",
        "        if current_task_idx >= TARGET_TASKS:\n",
        "            if records:\n",
        "                run_semgrep_batch(records)\n",
        "                for r in records: r.pop(\"code_text\", None)\n",
        "                shard_path = CHECKPOINTS_DIR / f\"shard_{shard_idx:04d}.parquet\"\n",
        "                pd.DataFrame(records).to_parquet(shard_path, index=False)\n",
        "                print(f\"[CHECKPOINT] Saved final shard {shard_idx} to {shard_path.name} ({len(records)} rows)\")\n",
        "            break\n"
    ]

for nb_path in glob.glob("notebooks/*.ipynb"):
    if "02" not in nb_path: continue
    is_test_run = "TEST" in nb_path
    
    with open(nb_path, "r", encoding="utf-8") as f:
        nb_data = json.load(f)

    for cell in nb_data.get("cells", []):
        if not cell.get("source"): continue
        source = cell["source"]
        
        # Replace Cell 4
        if any("CELL 4:" in line for line in source):
            cell["source"] = CELL_4_CODE
            
        # Replace Cell 5
        elif any("CELL 5:" in line for line in source):
            cell["source"] = build_cell_5(is_test_run)

    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb_data, f, indent=1)

print("Batch processing implemented successfully!")

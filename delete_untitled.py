import shutil
import subprocess
import json

NLM_PATH = shutil.which("nlm") or "nlm"

def get_notebooks():
    result = subprocess.run([NLM_PATH, "notebook", "list", "--json"], capture_output=True, text=True)
    return json.loads(result.stdout)

def delete_notebook(notebook_id):
    print(f"Deleting notebook: {notebook_id}...")
    result = subprocess.run([NLM_PATH, "notebook", "delete", notebook_id, "--confirm"], capture_output=True, text=True)
    if result.returncode == 0:
        print(f"  Successfully deleted {notebook_id}")
    else:
        print(f"  Failed to delete {notebook_id}: {result.stderr}")

def main():
    notebooks = get_notebooks()
    # タイトルが空、または "Untitled", " " などのノートブックを特定
    targets = [nb['id'] for nb in notebooks if not (nb.get("title") or "").strip() or nb.get("title") == "Untitled Notebook"]
    
    print(f"Found {len(targets)} notebooks to delete.")
    
    for notebook_id in targets:
        delete_notebook(notebook_id)

if __name__ == "__main__":
    main()

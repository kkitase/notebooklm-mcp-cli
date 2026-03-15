import shutil
import subprocess
import json
import concurrent.futures

NLM_PATH = shutil.which("nlm") or "nlm"

def get_notebooks():
    result = subprocess.run([NLM_PATH, "notebook", "list", "--json"], capture_output=True, text=True)
    return json.loads(result.stdout)

def get_notes(notebook_id):
    result = subprocess.run([NLM_PATH, "note", "list", notebook_id, "--json"], capture_output=True, text=True)
    try:
        data = json.loads(result.stdout)
        return data.get("notes", [])
    except:
        return []

def main():
    notebooks = get_notebooks()
    print(f"Total notebooks found: {len(notebooks)}")
    
    # 1. Check for notebooks with blank titles
    blank_notebooks = [nb for nb in notebooks if not (nb.get("title") or "").strip()]
    if blank_notebooks:
        print(f"Notebooks with blank titles: {len(blank_notebooks)}")
        for nb in blank_notebooks:
            print(f"  - Notebook ID: {nb['id']}")

    # 2. Check for notes with blank titles in all notebooks
    print("\nScanning all notebooks for blank-titled notes...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        future_to_nb = {executor.submit(get_notes, nb['id']): nb for nb in notebooks}
        for future in concurrent.futures.as_completed(future_to_nb):
            nb = future_to_nb[future]
            notes = future.result()
            for note in notes:
                if not (note.get("title") or "").strip():
                    print(f"  - Blank Note found! Note ID: {note['id']} (in Notebook: {nb['id']} - {nb.get('title')})")

if __name__ == "__main__":
    main()

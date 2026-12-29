import os

IGNORE_DIRS = {'__pycache__', '.git', '.idea', '.venv', 'node_modules', '.mypy_cache', '.pytest_cache'}
IGNORE_EXTS = {'.pyc', '.pyo', '.pyd', '.class'}

def print_tree(dir_path, prefix=""):
    try:
        entries = sorted(os.listdir(dir_path))
    except OSError:
        return

    entries = [e for e in entries if e not in IGNORE_DIRS and not any(e.endswith(ext) for ext in IGNORE_EXTS)]
    
    for i, entry in enumerate(entries):
        is_last = (i == len(entries) - 1)
        path = os.path.join(dir_path, entry)
        
        connector = "└── " if is_last else "├── "
        print(f"{prefix}{connector}{entry}")
        
        if os.path.isdir(path):
            extension = "    " if is_last else "│    "
            print_tree(path, prefix + extension)

for root_folder in ['core', 'node_config', 'src']:
    if os.path.exists(root_folder):
        print(f"{root_folder}/")
        print_tree(root_folder)
        print()

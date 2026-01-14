import os
import subprocess
import shutil
from dotenv import load_dotenv

def run(repo_path, main_branch=None, extra_args=None):
    """
    Open a repo in VSCode by (partial) repo name.
    """
    load_dotenv()
    code_path = shutil.which("code")
    project_root = os.getenv("RM_PROJECT_ROOT")
    if not project_root:
        print("[ERROR] RM_PROJECT_ROOT not set in .env")
        return

    if not extra_args or len(extra_args) < 1:
        print("[ERROR] You must provide a repo name (or part of it). Example:")
        print("  python manage_repos.py open front")
        return

    search_term = extra_args[0].lower()

    # Find all repo directories under RM_PROJECT_ROOT
    try:
        all_repos = [
            name for name in os.listdir(project_root)
            if os.path.isdir(os.path.join(project_root, name))
        ]
    except FileNotFoundError:
        print(f"[ERROR] RM_PROJECT_ROOT path not found: {project_root}")
        return

    # Partial match
    matches = [repo for repo in all_repos if search_term in repo.lower()]

    if not matches:
        print(f"[ERROR] No repos match '{search_term}' in {project_root}")
        return

    if len(matches) > 1:
        print(f"[INFO] Multiple matches found for '{search_term}':")
        for m in matches:
            print(f"  - {m}")
        print("Please be more specific.")
        return

    repo_name = matches[0]
    repo_path = os.path.join(project_root, repo_name)

    print(f"[INFO] Opening {repo_name} in VSCode...")
    try:
        subprocess.Popen([code_path, repo_path])  # non-blocking
    except FileNotFoundError:
        print("[ERROR] 'code' command not found. Make sure VSCode CLI is installed.")

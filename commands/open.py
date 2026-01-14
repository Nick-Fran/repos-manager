import subprocess
import shutil

from utils.repo_finder import find_repo_by_name

def run(repo_path, main_branch=None, extra_args=None):
    """
    Open a repo in VSCode by (partial) repo name.
    """
    code_path = shutil.which("code")
    repo = find_repo_by_name(extra_args)

    repo_name = repo["repo_name"]
    repo_path = repo["repo_path"]

    print(f"[INFO] Opening {repo_name} in VSCode...")
    try:
        subprocess.Popen([code_path, repo_path])  # non-blocking
    except FileNotFoundError:
        print("[ERROR] 'code' command not found. Make sure VSCode CLI is installed.")

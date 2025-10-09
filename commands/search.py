import os
import subprocess
from dotenv import load_dotenv

def run(repo_path, main_branch=None, extra_args=None):
    """
    Search for a keyword/text in all repos defined in PROJECT_ROOT.
    Usage:
        python repos_manager.py search <keyword>
    """
    load_dotenv()
    project_root = os.getenv("PROJECT_ROOT")
    if not project_root:
        print("[ERROR] PROJECT_ROOT not set in .env")
        return

    if not extra_args or len(extra_args) < 1:
        print("[ERROR] You must provide a search term. Example:")
        print("  python manage_repos.py search jwt")
        return

    keyword = " ".join(extra_args).strip()

    try:
        all_repos = [
            name for name in os.listdir(project_root)
            if os.path.isdir(os.path.join(project_root, name))
        ]
    except FileNotFoundError:
        print(f"[ERROR] PROJECT_ROOT path not found: {project_root}")
        return

    print(f"\n🔍 Searching for '{keyword}' in {len(all_repos)} repositories...\n")

    for repo_name in all_repos:
        repo_path = os.path.join(project_root, repo_name)

        # Skip non-git repos
        if not os.path.isdir(os.path.join(repo_path, ".git")):
            continue

        # Prefer git grep (faster, ignores .gitignore), fallback to grep
        try:
            result = subprocess.run(
                ["git", "grep", "-n", "--color=never", keyword],
                cwd=repo_path,
                text=True,
                capture_output=True,
                check=False
            )
        except FileNotFoundError:
            # fallback to normal grep
            result = subprocess.run(
                ["grep", "-rn", keyword, repo_path],
                text=True,
                capture_output=True,
                check=False
            )

        if result.stdout.strip():
            print(f"📁 {repo_name}:")
            for line in result.stdout.strip().splitlines():
                print("   ", line)
            print()  # blank line between repos

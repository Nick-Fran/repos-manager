import os
import subprocess
from dotenv import load_dotenv

def run(repo_path, main_branch=None, extra_args=None):
    """
    Search for a keyword/text in all repos defined in RM_PROJECT_ROOT.
    Usage:
        python repos_manager.py search <keyword> [-i|--ignore-case]
    """
    load_dotenv()
    project_root = os.getenv("RM_PROJECT_ROOT")
    if not project_root:
        print("[ERROR] RM_PROJECT_ROOT not set in .env")
        return

    if not extra_args or len(extra_args) < 1:
        print("[ERROR] You must provide a search term. Example:")
        print("  python manage_repos.py search jwt [-i]")
        return

    # ---- FLAG PARSING ----
    ignore_case = False
    cleaned_args = []

    for arg in extra_args:
        if arg in ("-i", "--ignore-case"):
            ignore_case = True
        else:
            cleaned_args.append(arg)

    if not cleaned_args:
        print("[ERROR] Search term missing after flags.")
        return

    keyword = " ".join(cleaned_args).strip()

    try:
        all_repos = [
            name for name in os.listdir(project_root)
            if os.path.isdir(os.path.join(project_root, name))
        ]
    except FileNotFoundError:
        print(f"[ERROR] RM_PROJECT_ROOT path not found: {project_root}")
        return

    case_msg = " (case-insensitive)" if ignore_case else ""
    print(f"\n🔍 Searching for '{keyword}' in {len(all_repos)} repositories{case_msg}...\n")

    for repo_name in all_repos:
        repo_path = os.path.join(project_root, repo_name)

        # Skip non-git repos
        if not os.path.isdir(os.path.join(repo_path, ".git")):
            continue

        git_grep_cmd = ["git", "grep", "-n", "--color=never"]
        grep_cmd = ["grep", "-rn"]

        if ignore_case:
            git_grep_cmd.append("-i")
            grep_cmd.append("-i")

        git_grep_cmd.append(keyword)
        grep_cmd.extend([keyword, repo_path])

        # Prefer git grep (faster, respects .gitignore)
        try:
            result = subprocess.run(
                git_grep_cmd,
                cwd=repo_path,
                text=True,
                capture_output=True,
                check=False
            )
        except FileNotFoundError:
            # fallback to normal grep
            result = subprocess.run(
                grep_cmd,
                text=True,
                capture_output=True,
                check=False
            )

        if result.stdout.strip():
            print(f"📁 {repo_name}:")
            for line in result.stdout.strip().splitlines():
                print("   ", line)
            print()

import os
import subprocess

def run_cmd(cmd, cwd=None):
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            text=True,
            capture_output=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Command failed in {cwd}: {' '.join(cmd)}")
        print(e.stderr.strip())
        return None

def run(repo_path, main_branch):
    """Update repo: stash, checkout, fetch, pull."""
    print(f"\n--- Updating repo: {repo_path} (branch: {main_branch}) ---")

    if not os.path.isdir(os.path.join(repo_path, ".git")):
        print(f"[SKIP] {repo_path} is not a git repository.")
        return

    run_cmd(["git", "stash", "--include-untracked"], cwd=repo_path)
    run_cmd(["git", "checkout", main_branch], cwd=repo_path)
    run_cmd(["git", "fetch", "origin"], cwd=repo_path)
    run_cmd(["git", "pull", "origin", main_branch], cwd=repo_path)

    print(f"[DONE] {repo_path}")

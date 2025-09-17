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
    """Show repo git status."""
    print(f"\n--- Status for repo: {repo_path} ---")

    if not os.path.isdir(os.path.join(repo_path, ".git")):
        print(f"[SKIP] {repo_path} is not a git repository.")
        return

    output = run_cmd(["git", "status", "-sb"], cwd=repo_path)
    if output:
        print(output)

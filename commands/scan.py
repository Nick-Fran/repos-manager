import os
import subprocess
from datetime import datetime
from dotenv import load_dotenv


def run(repo_path=None, main_branch=None, extra_args=None):
    """
    Scan a repo for vulnerabilities using Trivy (Docker-based),
    resolving the repo via RM_PROJECT_ROOT with partial name matching.
    Reports are saved under:
        repo_manager/.trivy/<repo-name>/
    """
    load_dotenv()
    project_root = os.getenv("RM_PROJECT_ROOT")

    if not project_root:
        print("[ERROR] RM_PROJECT_ROOT not set in .env")
        return

    if not extra_args or len(extra_args) < 1:
        print("[ERROR] You must provide a repo name (or part of it). Example:")
        print("  python repos_manager.py scan front")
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
    target_repo_path = os.path.join(project_root, repo_name)

    print(f"[INFO] Scanning repository: {repo_name}")

    # --------------------------------------------------
    # Centralized Trivy reports location (repo_manager)
    # --------------------------------------------------
    repo_manager_root = os.getcwd()
    trivy_root = os.path.join(repo_manager_root, ".trivy", repo_name)
    os.makedirs(trivy_root, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    report_file = os.path.join(trivy_root, f"trivy-{timestamp}.txt")

    command = [
        "docker", "run", "--rm",
        "-v", f"{target_repo_path}:/repo",
        "aquasec/trivy",
        "fs",
        "--scanners", "vuln",
        "--severity", "HIGH,CRITICAL",
        "/repo"
    ]

    try:
        with open(report_file, "w", encoding="utf-8") as f:
            subprocess.run(
                command,
                stdout=f,
                stderr=subprocess.STDOUT,
                check=False
            )

        print("[OK] Trivy scan completed")
        print(f"[INFO] Report saved to:")
        print(f"       {report_file}")

        # Quick summary
        with open(report_file, "r", encoding="utf-8") as f:
            output = f.read()

        if "CRITICAL" in output or "HIGH" in output:
            print("[WARN] HIGH or CRITICAL vulnerabilities detected")
        else:
            print("[OK] No HIGH or CRITICAL vulnerabilities found")

    except FileNotFoundError:
        print("[ERROR] Docker not found. Is Docker installed and running?")
    except Exception as e:
        print(f"[ERROR] Trivy scan failed: {e}")

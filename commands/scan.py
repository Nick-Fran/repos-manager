import os
import subprocess
from datetime import datetime

from utils.repo_finder import find_repo_by_name

def run(repo_path=None, main_branch=None, extra_args=None):
    """
    Scan a repo for vulnerabilities using Trivy (Docker-based),
    resolving the repo via RM_PROJECT_ROOT with partial name matching.
    Reports are saved under:
        repo_manager/.trivy/<repo-name>/
    """
    repo = find_repo_by_name(extra_args)

    repo_name = repo["repo_name"]
    target_repo_path = repo["repo_path"]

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

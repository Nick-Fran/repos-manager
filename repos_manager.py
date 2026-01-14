import csv
import os
import sys
import importlib
from dotenv import load_dotenv

def load_command(command_name):
    """Dynamically import a command module from commands/"""
    try:
        return importlib.import_module(f"commands.{command_name}")
    except ModuleNotFoundError:
        print(f"[ERROR] Unknown command: {command_name}")
        sys.exit(1)

def main():
    if len(sys.argv) < 2:
        print("Usage: python manage_repos.py <command>")
        sys.exit(1)

    command_name = sys.argv[1]
    command_module = load_command(command_name)

    # Load env file
    load_dotenv()
    project_root = os.getenv("RM_PROJECT_ROOT")
    if not project_root:
        print("[ERROR] RM_PROJECT_ROOT not set in .env")
        sys.exit(1)
    
    print(f"[INFO] RM_PROJECT_ROOT {project_root}")

    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "repos.csv")
    if not os.path.isfile(csv_path):
        print(f"[ERROR] repos.csv not found near {__file__}")
        sys.exit(1)

    with open(csv_path, newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)

        for row in reader:
            repo_name = row["repo_name"].strip()
            main_branch = row["main_branch"].strip()
            repo_path = os.path.join(project_root, repo_name)

            if command_name in ("open", "search", "scan"):
              # Only run once with provided repo name
              extra_args = sys.argv[2:]  # everything after "open"
              command_module.run(repo_path, main_branch, extra_args)
              break  # stop after opening
            else:
              if not os.path.isdir(repo_path):
                  print(f"[SKIP] Repo folder not found: {repo_name}")
                  continue

              # Run the selected command
              command_module.run(repo_path, main_branch)

if __name__ == "__main__":
    main()

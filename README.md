# Repos Manager

Repos Manager is a Python CLI tool designed to help you manage, inspect, and operate on multiple local Git repositories from a single place. It is especially useful when working with many repositories (microservices, multi-repo setups, experiments, etc.).

The project was originally created on **Windows** and is fully usable on **Linux / WSL / macOS**, following best practices for virtual environments and dependency management.

---

## ✨ Main Goals

* Manage multiple repositories under a single `RM_PROJECT_ROOT`
* Execute common operations (search, open, scan, etc.) across many repos
* Keep the environment reproducible and OS-agnostic

---

## 📦 Environment Setup

### Requirements

* Python **3.10+**
* Linux / WSL / macOS (Windows supported via WSL)

### Virtual Environment (recommended)

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

---

## First-time setup

```bash
git clone <repo>
cd repo
chmod +x scripts/*.sh
./scripts/setup.sh
./scripts/run_trivy.sh
```

---

## 📄 Dependency Management

Dependencies are defined in `requirements.txt` and are generated automatically by scanning the actual imports used in the project.

### Generate `requirements.txt`

```bash
pipreqs . --force --ignore .venv,node_modules,dist,build,.git
```

> ⚠️ The ignore list is important when running in **WSL**, since some files may not be UTF-8 encoded due to Windows origins.

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

---

## 🧠 Encoding & WSL Notes

* The repository was created on **Windows** and may contain non-UTF-8 encoded files
* Linux / WSL enforces UTF-8 strictly
* Tools like `pipreqs` may fail without ignore flags due to encoding issues

Recommended safe command:

```bash
pipreqs . --force --ignore-errors --ignore .venv,.git
```

To prevent future issues, ensure editors save files as UTF-8.

---

## 🗂 Project Structure

```text
repos_manager/
├── .venv/                # Virtual environment (ignored by git)
├── requirements.txt      # Project dependencies
├── repos_manager.py      # CLI entry point
├── commands/             # Individual command implementations
├── repos.csv             # Repository configuration file
├── .env                  # Environment variables
├── .gitignore
└── README.md
```

---

## 📄 CSV Input File Specification

This project expects a CSV file as input to define the repositories to be managed.

### File Name

The file **must** be named:

```text
repos.csv
```

> ⚠️ The filename is mandatory. Using a different name will cause the project to fail to load the repository configuration.

### CSV Format

The CSV file must contain a header row with the following columns:

| Column Name   | Description                                                                  |
| ------------- | ---------------------------------------------------------------------------- |
| `repo_name`   | Name or identifier of the repository                                         |
| `main_branch` | The main/default branch of the repository (e.g. `main`, `master`, `develop`) |

### Example

```csv
repo_name,main_branch
repo-manager,main
api-service,develop
frontend-app,master
```

---

## 🔧 Environment Configuration

The project requires an environment file to be present.

### Environment File

Create a `.env` file with the following variable:

```env
RM_PROJECT_ROOT=/path/to/repos
```

* `RM_PROJECT_ROOT` defines the base directory where all repositories listed in `repos.csv` are located
* The directory must exist and the application must have read/write permissions

---

## 📝 Notes

* The order of the CSV columns **must** match the header definition
* Values are case-sensitive unless explicitly handled by the application
* Empty lines in `repos.csv` should be avoided
* The `.venv` directory must **not** be committed to git

---

## 🚀 Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python repos_manager.py
```


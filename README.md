# Repos Manager

## CSV Input File Specification

This project expects a CSV file as input to define the repositories to be managed.

## File Name

The file **must** be named:

```
repos.csv
```

> ⚠️ Note: The filename is mandatory. Using a different name will cause the project to fail to load the repository configuration.

## CSV Format

The CSV file must contain a header row with the following columns:

| Column Name   | Description                                                                  |
| ------------- | ---------------------------------------------------------------------------- |
| `repo_name`   | Name or identifier of the repository                                         |
| `main_branch` | The main/default branch of the repository (e.g. `main`, `master`, `develop`) |

## Example

```csv
repo_name,main_branch
repo-manager,main
api-service,develop
frontend-app,master
```

## Environment Configuration

The project also requires an environment file to be present.

### Environment File

Create a `.env` file with the following variable:

```
PROJECT_ROOT=/path/to/repos
```

* `PROJECT_ROOT` defines the base directory where all repositories listed in `respos.csv` will be stored.
* The directory must exist and the application must have read/write permissions.

---

## Notes

* The order of the columns **must** match the header definition.
* Values are case-sensitive unless explicitly handled by the application.
* Empty lines should be avoided.

Make sure this file is present and correctly formatted before running the project.

# Contributing to Amazon Agentic Workstream

Thank you for contributing! This guide will help you get started.

## First-Time Setup

### Prerequisites

- Python 3.8 or higher
- Git

### Setup Steps

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd amazon-tau-bench-tasks
   ```

2. **Run the setup script** (Recommended)

   **Linux/macOS:**

   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

   **Windows (PowerShell):**

   ```powershell
   .\setup.ps1
   ```

3. **Verify pre-commit is working**
   ```bash
   pre-commit run --all-files
   ```

## Code Quality Standards

This project uses pre-commit hooks to maintain code quality. The hooks will run automatically before each commit and check:

- **Code Quality**: Validates tool files for proper structure and functionality
- **Tool Functionality**: Tests that tools work correctly
- **Standard Checks**: Trailing whitespace, file endings, YAML/JSON syntax, file size limits

### What happens during a commit?

When you run `git commit`, the pre-commit hooks will:

1. Automatically run on any modified files matching the configured patterns
2. Block the commit if any checks fail
3. Show you what needs to be fixed

### Manual Pre-commit Checks

To run pre-commit checks manually on specific files:

```bash
pre-commit run --files path/to/file.py
```

To run on all files:

```bash
pre-commit run --all-files
```

To skip pre-commit hooks (NOT RECOMMENDED):

```bash
git commit --no-verify
```

⚠️ **Warning**: Skipping pre-commit hooks should only be done in exceptional circumstances and may result in PR rejection.

## Troubleshooting

### Pre-commit not running after git pull

If you pulled changes that updated `.pre-commit-config.yaml`, you may need to reinstall hooks:

```bash
pre-commit install --install-hooks --overwrite
```

### Pre-commit hooks failing

If hooks are failing:

1. Read the error message carefully - it will tell you what's wrong
2. Fix the issues in your code
3. Stage the fixes with `git add`
4. Try committing again

### Pre-commit package installed but hooks not working

This usually means you forgot to run `pre-commit install`. Run:

```bash
pre-commit install
```

## Getting Help

If you encounter issues not covered here:

1. Check the main [README.md](README.md) for general project information
2. Review the [.pre-commit-config.yaml](.pre-commit-config.yaml) to understand what checks are running
3. Contact your pod lead for assistance

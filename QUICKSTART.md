# Quick Start Guide

## Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

## Run the Demo

The fastest way to see the analyzer in action:

```bash
python demo.py
```

This will analyze the `example_project` and show you how changing `utils/helpers.py` impacts the rest of the codebase.

## Analyze Your Own Project

### Basic Usage

```bash
python main.py --repo_path /path/to/your/project --changed_files src/module.py
```

### Multiple Files

```bash
python main.py --repo_path ./myproject --changed_files src/a.py src/b.py src/c.py
```

### Custom Output Location

```bash
python main.py --repo_path ./myproject --changed_files src/a.py --output_dir ./reports
```

## Understanding the Output

### Console Output

You'll see:
- Number of files scanned
- Dependencies found
- Impact analysis (direct + transitive)
- Risk score and level
- Detailed breakdown of affected files

### Generated Files

1. **impact_report.json** - Machine-readable JSON report
2. **dependency_graph.png** - Visual graph with color-coded nodes:
   - 🔴 Red: Changed files
   - 🟠 Orange: Direct impacts
   - 🟡 Yellow: Transitive impacts
   - ⚪ Gray: Unaffected files

## Risk Levels

- **LOW (0-25)**: Safe to proceed
- **MEDIUM (25-50)**: Standard review
- **HIGH (50-75)**: Thorough review needed
- **CRITICAL (75-100)**: Extra caution required

## Common Use Cases

### Before Refactoring

```bash
python main.py --repo_path . --changed_files core/database.py
```

Check the blast radius before making changes to core modules.

### Code Review

```bash
python main.py --repo_path . --changed_files $(git diff --name-only main)
```

Assess the impact of changes in a pull request.

### Dependency Analysis

```bash
python main.py --repo_path . --changed_files utils/helpers.py
```

Understand which parts of the codebase depend on utility modules.

## Tips

1. **Large Codebases**: The tool handles large repos efficiently, but visualization may be limited to most relevant nodes
2. **Relative Paths**: You can use relative paths from the repo root
3. **Multiple Changes**: Analyze multiple files at once to see combined impact
4. **CI Integration**: Use the JSON output for automated checks in CI/CD pipelines

## Troubleshooting

### "File not found in dependency graph"

The file might:
- Not exist in the repository
- Not be a Python file
- Be in an excluded directory (venv, __pycache__, etc.)

### "No Python files found"

Check that:
- The repo path is correct
- The directory contains .py files
- Files aren't all in excluded directories

## Next Steps

- Read the full [README.md](README.md) for architecture details
- Explore the `example_project` to understand the dependency structure
- Integrate into your CI/CD pipeline for automated impact analysis

---

**Questions?** Check the README.md for detailed documentation.

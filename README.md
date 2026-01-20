# Code Dependency & Impact Analyzer

A production-grade static analysis tool for predicting the "blast radius" of code changes by analyzing file dependencies in Python projects.

## Problem Statement

In large-scale codebases (Google-style monorepos), understanding the impact of code changes is critical for:

- **Risk Assessment**: Determining how risky a change is before deployment
- **Code Review Prioritization**: Focusing review effort on high-impact changes
- **Testing Strategy**: Identifying which tests need to run based on changes
- **Refactoring Safety**: Understanding dependencies before making structural changes
- **Team Coordination**: Knowing which teams/services might be affected

This tool provides deterministic, explainable analysis without relying on LLMs or heuristics-based guessing.

## Why This Matters

In modern software engineering:

1. **Scale**: Codebases can contain thousands of files with complex interdependencies
2. **Velocity**: Teams need fast feedback on change impact
3. **Safety**: Understanding blast radius prevents production incidents
4. **Efficiency**: Automated analysis saves engineering time

Traditional approaches (manual inspection, grep-based searches) don't scale. This tool provides:

- **Complete dependency mapping** using AST parsing
- **Transitive impact analysis** through graph traversal
- **Quantified risk scores** based on measurable factors
- **Visual representations** for human understanding

## Architecture Overview

The tool follows a clean, modular architecture with clear separation of concerns:

```
┌─────────────────┐
│  file_scanner   │  Discovers Python files in repository
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ dependency_     │  Parses AST to extract imports
│ parser          │  Maps imports to actual files
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ graph_builder   │  Builds directed dependency graph
│                 │  Supports traversal operations
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ impact_analyzer │  Computes blast radius
│                 │  Distinguishes direct vs transitive
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ risk_scorer     │  Calculates risk score
│                 │  Classifies as LOW/MEDIUM/HIGH/CRITICAL
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ graph_          │  Generates visual representation
│ visualizer      │  Highlights impacted files
└─────────────────┘
```

### Module Responsibilities

- **file_scanner.py**: Repository scanning and path normalization
- **dependency_parser.py**: AST-based import extraction and resolution
- **graph_builder.py**: NetworkX-based graph construction and traversal
- **impact_analyzer.py**: Blast radius computation with depth analysis
- **risk_scorer.py**: Heuristic-based risk quantification
- **graph_visualizer.py**: Matplotlib-based graph rendering
- **main.py**: CLI orchestration and output formatting

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

```bash
# Clone or download the project
cd code-impact-analyzer

# Install dependencies
pip install -r requirements.txt
```

### Dependencies

- **networkx**: Graph data structure and algorithms
- **matplotlib**: Graph visualization

## Usage

### Basic Usage

Analyze the impact of changes to a single file:

```bash
python main.py --repo_path /path/to/your/project --changed_files src/utils.py
```

### Multiple Files

Analyze the impact of changes to multiple files:

```bash
python main.py --repo_path ./myproject --changed_files src/a.py src/b.py src/c.py
```

### Custom Output Directory

Specify where to save reports:

```bash
python main.py --repo_path ./myproject --changed_files src/a.py --output_dir ./reports
```

### Skip Visualization

For faster execution without graph visualization:

```bash
python main.py --repo_path ./myproject --changed_files src/a.py --no_visualization
```

## Output

The tool generates two types of output:

### 1. Console Report

A formatted, human-readable report printed to the console:

```
================================================================================
  CODE DEPENDENCY & IMPACT ANALYZER
================================================================================

[1/6] Scanning repository for Python files...
      Found 45 Python files
[2/6] Parsing dependencies using AST...
      Found 123 dependency relationships
[3/6] Building dependency graph...
      Graph: 45 nodes, 123 edges
[4/6] Validating changed files...
      Analyzing impact of 1 changed file(s)
[5/6] Analyzing impact (blast radius)...
      Direct impacts: 3 file(s)
      Transitive impacts: 8 file(s)
      Total impacted: 11 file(s)
      Max dependency depth: 3
[6/6] Calculating risk score...
      Risk Score: 42.50/100
      Risk Level: MEDIUM

================================================================================
  IMPACT ANALYSIS REPORT
================================================================================

  Repository                     : /path/to/project
  Total Python Files             : 45
  Total Dependencies             : 123

  Changed Files                  : 1
                                 : src/utils.py

  Total Impacted Files           : 11
  Direct Impacts                 : 3
  Transitive Impacts             : 8
  Max Dependency Depth           : 3

  Risk Score                     : 42.50/100
  Risk Level                     : MEDIUM
  Description                    : Medium risk - Changes affect a moderate portion of the codebase

================================================================================
  DETAILED IMPACT BREAKDOWN
================================================================================

  Changed: src/utils.py
    Direct impacts (3):
      - src/services/auth.py
      - src/services/data.py
      - src/api/handlers.py
    Transitive impacts (8):
      - src/api/routes.py
      - src/api/middleware.py
      - src/main.py
      ... and 5 more

================================================================================
  SAVING REPORTS
================================================================================

  JSON report saved to: ./output/impact_report.json
  Visualization saved to: ./output/dependency_graph.png

================================================================================
  Analysis complete!
================================================================================
```

### 2. JSON Report

A structured JSON file (`impact_report.json`) containing:

```json
{
  "changed_files": ["src/utils.py"],
  "total_impacted_files": 11,
  "direct_impact_count": 3,
  "transitive_impact_count": 8,
  "max_dependency_depth": 3,
  "impacts": {
    "src/utils.py": {
      "direct_impacts": [
        "src/services/auth.py",
        "src/services/data.py",
        "src/api/handlers.py"
      ],
      "transitive_impacts": [
        "src/api/routes.py",
        "src/api/middleware.py",
        "src/main.py"
      ],
      "total_impact": 11
    }
  },
  "risk_assessment": {
    "score": 42.50,
    "level": "MEDIUM",
    "factors": {
      "impacted_files": 11,
      "total_files": 45,
      "impact_ratio": 24.44,
      "max_depth": 3,
      "impact_count_score": 48.89,
      "depth_score": 30.00,
      "ratio_score": 24.44
    }
  }
}
```

### 3. Dependency Graph Visualization

A PNG image (`dependency_graph.png`) showing:

- **Red nodes**: Changed files
- **Orange nodes**: Directly impacted files
- **Yellow nodes**: Transitively impacted files
- **Gray nodes**: Unaffected files

Arrows show dependency direction (A → B means A imports B).

## Risk Scoring Methodology

The risk score (0-100) is calculated using three weighted factors:

1. **Impact Count (40%)**: Number of impacted files relative to codebase size
2. **Dependency Depth (30%)**: How far changes propagate through the dependency chain
3. **Impact Ratio (30%)**: Percentage of total codebase affected

### Risk Levels

- **LOW (0-25)**: Minimal impact, safe to proceed
- **MEDIUM (25-50)**: Moderate impact, standard review recommended
- **HIGH (50-75)**: Significant impact, thorough review required
- **CRITICAL (75-100)**: Extensive impact, extra caution and testing needed

## Example Scenarios

### Scenario 1: Utility Function Change

```bash
python main.py --repo_path ./myapp --changed_files utils/helpers.py
```

**Expected Output**: HIGH risk if the utility is widely used across the codebase.

### Scenario 2: Leaf Module Change

```bash
python main.py --repo_path ./myapp --changed_files features/experimental/new_feature.py
```

**Expected Output**: LOW risk if the module is not imported by other files.

### Scenario 3: Core Module Refactoring

```bash
python main.py --repo_path ./myapp --changed_files core/database.py core/auth.py
```

**Expected Output**: CRITICAL risk if these are foundational modules.

## Limitations

- **Python Only**: Currently supports Python projects only
- **Static Analysis**: Cannot detect dynamic imports (e.g., `importlib`, `__import__`)
- **Local Scope**: Only analyzes files within the repository (external packages ignored)
- **No Runtime Analysis**: Does not consider runtime behavior or conditional imports

## Future Enhancements

Potential improvements for production deployment:

- Multi-language support (JavaScript, Java, Go)
- Integration with CI/CD pipelines
- Historical impact tracking
- Test coverage correlation
- Performance optimization for massive monorepos
- API server mode for continuous analysis

## Design Principles

This tool was built following software engineering best practices:

1. **Modularity**: Clear separation of concerns, single responsibility
2. **Readability**: Self-documenting code with comprehensive docstrings
3. **Determinism**: No randomness, same input always produces same output
4. **Explainability**: All scores and classifications have clear reasoning
5. **Testability**: Pure functions and dependency injection for easy testing
6. **Scalability**: Efficient algorithms (graph traversal, caching)

## License

This is an internal engineering tool. Use it responsibly.

## Contributing

For bugs, feature requests, or improvements, please follow standard code review processes.

---

**Built with engineering rigor for engineering teams.**

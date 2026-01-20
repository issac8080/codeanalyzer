# Usage Examples

This document provides practical examples of using the Code Dependency & Impact Analyzer in real-world scenarios.

## Example 1: Analyzing a Utility Module Change

**Scenario**: You're about to refactor `utils/helpers.py`, which contains commonly used utility functions.

```bash
python main.py --repo_path ./myproject --changed_files utils/helpers.py
```

**Expected Output**:
```
Risk Score: 65.30/100
Risk Level: HIGH
Total Impacted: 23 files
Direct Impacts: 8 files
Transitive Impacts: 15 files
```

**Interpretation**: This is a high-risk change because the utility module is widely used. Consider:
- Breaking the change into smaller pieces
- Adding comprehensive tests
- Coordinating with teams that own the impacted files

## Example 2: Multiple File Changes

**Scenario**: You're working on a feature that requires changes to multiple related files.

```bash
python main.py --repo_path ./myproject --changed_files \
    services/auth.py \
    services/database.py \
    api/handlers.py
```

**Expected Output**:
```
Risk Score: 78.45/100
Risk Level: CRITICAL
Total Impacted: 35 files
Max Dependency Depth: 4
```

**Interpretation**: Multiple core module changes create a critical risk. Actions:
- Ensure thorough code review
- Run full test suite
- Consider staged rollout
- Notify dependent teams

## Example 3: Leaf Module (Low Risk)

**Scenario**: Adding a new experimental feature that doesn't affect existing code.

```bash
python main.py --repo_path ./myproject --changed_files features/experimental/new_feature.py
```

**Expected Output**:
```
Risk Score: 5.20/100
Risk Level: LOW
Total Impacted: 0 files
Direct Impacts: 0 files
```

**Interpretation**: Safe to proceed with minimal review. The feature is isolated.

## Example 4: Pre-Commit Hook Integration

**Scenario**: Automatically analyze impact before committing changes.

Create `.git/hooks/pre-commit`:

```bash
#!/bin/bash

# Get list of changed Python files
CHANGED_FILES=$(git diff --cached --name-only --diff-filter=ACM | grep '\.py$')

if [ -z "$CHANGED_FILES" ]; then
    exit 0
fi

# Run impact analysis
python /path/to/codeanalyzer/main.py \
    --repo_path . \
    --changed_files $CHANGED_FILES \
    --no_visualization

# Check exit code
if [ $? -ne 0 ]; then
    echo "Impact analysis failed!"
    exit 1
fi

echo "Impact analysis complete. Check output/ for reports."
exit 0
```

## Example 5: CI/CD Pipeline Integration

**Scenario**: Analyze pull request impact in GitHub Actions.

`.github/workflows/impact-analysis.yml`:

```yaml
name: Impact Analysis

on:
  pull_request:
    branches: [ main ]

jobs:
  analyze:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      
      - name: Get changed files
        id: changed-files
        uses: tj-actions/changed-files@v35
        with:
          files: |
            **/*.py
      
      - name: Run impact analysis
        run: |
          python main.py \
            --repo_path . \
            --changed_files ${{ steps.changed-files.outputs.all_changed_files }} \
            --output_dir ./impact-reports
      
      - name: Upload reports
        uses: actions/upload-artifact@v2
        with:
          name: impact-analysis
          path: impact-reports/
      
      - name: Comment on PR
        uses: actions/github-script@v6
        with:
          script: |
            const fs = require('fs');
            const report = JSON.parse(fs.readFileSync('./impact-reports/impact_report.json'));
            
            const comment = `## 📊 Impact Analysis
            
            **Risk Level**: ${report.risk_assessment.level}
            **Risk Score**: ${report.risk_assessment.score}/100
            
            **Impact Summary**:
            - Total Impacted Files: ${report.total_impacted_files}
            - Direct Impacts: ${report.direct_impact_count}
            - Transitive Impacts: ${report.transitive_impact_count}
            
            See artifacts for detailed report and visualization.
            `;
            
            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: comment
            });
```

## Example 6: Comparing Different Changes

**Scenario**: You have two approaches to implement a feature. Compare their impact.

**Approach A**: Modify core module
```bash
python main.py --repo_path . --changed_files core/database.py --output_dir ./reports/approach_a
```

**Approach B**: Create new module
```bash
python main.py --repo_path . --changed_files features/new_module.py --output_dir ./reports/approach_b
```

Compare the risk scores to make an informed decision.

## Example 7: Analyzing Yourself (Meta-Analysis)

**Scenario**: Analyze the impact of changes to the analyzer itself!

```bash
cd /path/to/codeanalyzer
python main.py --repo_path . --changed_files analyzer/graph_builder.py
```

This helps understand the analyzer's own architecture.

## Example 8: Batch Analysis Script

**Scenario**: Analyze impact of all files in a directory.

```bash
#!/bin/bash

for file in src/services/*.py; do
    echo "Analyzing: $file"
    python main.py \
        --repo_path . \
        --changed_files "$file" \
        --output_dir "./reports/$(basename $file .py)"
done
```

## Example 9: Risk Threshold Enforcement

**Scenario**: Fail CI if risk is too high.

```python
#!/usr/bin/env python3
import json
import sys

# Read the impact report
with open('output/impact_report.json') as f:
    report = json.load(f)

risk_score = report['risk_assessment']['score']
risk_level = report['risk_assessment']['level']

# Define threshold
MAX_ALLOWED_SCORE = 75.0

if risk_score > MAX_ALLOWED_SCORE:
    print(f"❌ Risk score {risk_score} exceeds threshold {MAX_ALLOWED_SCORE}")
    print(f"   Risk level: {risk_level}")
    print(f"   Impacted files: {report['total_impacted_files']}")
    print("\nRequires senior engineer approval.")
    sys.exit(1)
else:
    print(f"✅ Risk score {risk_score} is within acceptable range")
    sys.exit(0)
```

## Example 10: Dependency Visualization Only

**Scenario**: Just want to visualize the dependency graph without analyzing specific changes.

```python
#!/usr/bin/env python3
from pathlib import Path
from analyzer.file_scanner import FileScanner
from analyzer.dependency_parser import DependencyParser
from analyzer.graph_builder import DependencyGraph
from visualize.graph_visualizer import GraphVisualizer

repo_path = Path('./myproject')

# Scan and parse
scanner = FileScanner(repo_path)
files = scanner.scan()

parser = DependencyParser(repo_path, files)
deps = parser.parse_all()

# Build graph
graph = DependencyGraph()
for f in files:
    graph.add_node(f)
graph.add_dependencies(deps)

# Visualize
viz = GraphVisualizer(graph, repo_path)
viz.visualize('dependency_graph.png')
```

## Tips for Effective Use

### 1. Regular Analysis
Run impact analysis regularly, not just before major changes:
```bash
# Weekly dependency health check
python main.py --repo_path . --changed_files $(find . -name "*.py" -mtime -7)
```

### 2. Focus on Core Modules
Identify and monitor your most critical files:
```bash
# Analyze all core modules
python main.py --repo_path . --changed_files core/*.py
```

### 3. Team Coordination
Share impact reports with affected teams:
```bash
# Generate report and share
python main.py --repo_path . --changed_files myfile.py
cp output/impact_report.json /shared/reports/$(date +%Y%m%d)-impact.json
```

### 4. Trend Analysis
Track risk scores over time:
```bash
# Log risk scores
python main.py --repo_path . --changed_files $FILES | \
    grep "Risk Score" >> risk_history.log
```

## Common Patterns

### High-Risk Indicators
- Risk Score > 75: Core module with many dependents
- Max Depth > 5: Deep dependency chains
- Impact Ratio > 50%: Change affects majority of codebase

### Low-Risk Indicators
- Risk Score < 25: Isolated module
- Direct Impacts = 0: No other files import it
- Max Depth = 0: No transitive dependencies

### Medium-Risk Indicators
- Risk Score 25-75: Moderate usage
- Mixed direct/transitive impacts
- Localized to specific subsystem

## Troubleshooting

### "File not found in dependency graph"
```bash
# Check if file exists and is Python
ls -la path/to/file.py

# Check if it's in an excluded directory
python -c "from analyzer.file_scanner import FileScanner; print(FileScanner.EXCLUDED_DIRS)"
```

### "No Python files found"
```bash
# Verify repository path
ls -la /path/to/repo

# Check for .py files
find /path/to/repo -name "*.py" | head
```

### Large Graph Visualization Issues
```bash
# Skip visualization for very large repos
python main.py --repo_path . --changed_files file.py --no_visualization
```

---

For more examples and use cases, see the [README.md](README.md) and [QUICKSTART.md](QUICKSTART.md).

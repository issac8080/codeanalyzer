"""
Demo script to showcase the Code Dependency & Impact Analyzer.

This script demonstrates the analyzer's capabilities using the example_project.
"""

import sys
from pathlib import Path

# Add the project root to the path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from analyzer.file_scanner import FileScanner
from analyzer.dependency_parser import DependencyParser
from analyzer.graph_builder import DependencyGraph
from analyzer.impact_analyzer import ImpactAnalyzer
from analyzer.risk_scorer import RiskScorer
from visualize.graph_visualizer import GraphVisualizer


def run_demo():
    """Run a demonstration of the analyzer."""
    
    print("\n" + "="*80)
    print("  CODE DEPENDENCY & IMPACT ANALYZER - DEMO")
    print("="*80 + "\n")
    
    # Setup
    repo_path = project_root / "example_project"
    
    print("Demo Scenario:")
    print("  We'll analyze what happens if we modify 'utils/helpers.py'")
    print("  This is a utility module used by multiple services.\n")
    
    # Step 1: Scan
    print("[Step 1] Scanning repository...")
    scanner = FileScanner(repo_path)
    python_files = scanner.scan()
    print(f"  Found {len(python_files)} Python files\n")
    
    # Step 2: Parse dependencies
    print("[Step 2] Parsing dependencies...")
    parser = DependencyParser(repo_path, python_files)
    dependency_pairs = parser.parse_all()
    print(f"  Found {len(dependency_pairs)} dependency relationships\n")
    
    # Step 3: Build graph
    print("[Step 3] Building dependency graph...")
    graph = DependencyGraph()
    for file in python_files:
        graph.add_node(file)
    graph.add_dependencies(dependency_pairs)
    print(f"  Graph: {graph.get_node_count()} nodes, {graph.get_edge_count()} edges\n")
    
    # Step 4: Analyze impact
    print("[Step 4] Analyzing impact of changing 'utils/helpers.py'...")
    changed_file = repo_path / "utils" / "helpers.py"
    
    analyzer = ImpactAnalyzer(graph)
    report = analyzer.analyze([changed_file])
    
    print(f"  Direct impacts: {report.get_direct_impact_count()} file(s)")
    print(f"  Transitive impacts: {report.get_transitive_impact_count()} file(s)")
    print(f"  Total impacted: {report.get_total_impacted_count()} file(s)")
    print(f"  Max depth: {report.max_depth}\n")
    
    # Step 5: Calculate risk
    print("[Step 5] Calculating risk score...")
    scorer = RiskScorer(total_files=len(python_files))
    risk_score = scorer.calculate_risk(report)
    
    print(f"  Risk Score: {risk_score.score:.2f}/100")
    print(f"  Risk Level: {risk_score.level.value}")
    print(f"  Description: {RiskScorer.get_risk_description(risk_score.level)}\n")
    
    # Step 6: Show detailed impact
    print("[Step 6] Detailed Impact Breakdown:")
    print("  Changed file: utils/helpers.py")
    
    direct = report.direct_impacts.get(changed_file, set())
    print(f"\n  Files that directly import helpers.py ({len(direct)}):")
    for dep in sorted(direct, key=lambda x: scanner.get_relative_path(x)):
        print(f"    -> {scanner.get_relative_path(dep)}")
    
    transitive = report.transitive_impacts.get(changed_file, set())
    print(f"\n  Files transitively affected ({len(transitive)}):")
    for dep in sorted(transitive, key=lambda x: scanner.get_relative_path(x)):
        print(f"    -> {scanner.get_relative_path(dep)}")
    
    # Step 7: Generate visualization
    print("\n[Step 7] Generating visualization...")
    output_dir = project_root / "output"
    output_dir.mkdir(exist_ok=True)
    
    viz_path = output_dir / "demo_graph.png"
    visualizer = GraphVisualizer(graph, repo_path)
    visualizer.visualize(str(viz_path), report, max_nodes=50)
    
    print(f"  Visualization saved to: {viz_path}\n")
    
    # Summary
    print("="*80)
    print("  DEMO COMPLETE")
    print("="*80)
    print("\nKey Insights:")
    print(f"  • Changing 'utils/helpers.py' affects {report.get_total_impacted_count()} other files")
    print(f"  • Changes propagate through {report.max_depth} levels of dependencies")
    print(f"  • Risk level: {risk_score.level.value}")
    print("\nThis demonstrates how a change to a utility module can have")
    print("cascading effects throughout the codebase.\n")


if __name__ == "__main__":
    try:
        run_demo()
    except Exception as e:
        print(f"\nError running demo: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

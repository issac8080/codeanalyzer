"""
Code Dependency & Impact Analyzer

A static analysis tool for predicting the blast radius of code changes
by analyzing file dependencies in Python projects.

Usage:
    python main.py --repo_path /path/to/repo --changed_files file1.py file2.py
"""

import argparse
import json
import sys
from pathlib import Path
from typing import List

from analyzer.file_scanner import FileScanner
from analyzer.dependency_parser import DependencyParser
from analyzer.graph_builder import DependencyGraph
from analyzer.impact_analyzer import ImpactAnalyzer
from analyzer.risk_scorer import RiskScorer
from visualize.graph_visualizer import GraphVisualizer


def print_separator(char='=', length=80):
    """Print a separator line."""
    print(char * length)


def print_section_header(title: str):
    """Print a formatted section header."""
    print_separator()
    print(f"  {title}")
    print_separator()


def print_table_row(col1: str, col2: str, col1_width: int = 30):
    """Print a formatted table row."""
    print(f"  {col1:<{col1_width}} : {col2}")


def main():
    """Main entry point for the CLI tool."""
    parser = argparse.ArgumentParser(
        description="Analyze code dependencies and predict impact of changes",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze impact of changes to a single file
  python main.py --repo_path ./myproject --changed_files src/utils.py

  # Analyze impact of changes to multiple files
  python main.py --repo_path ./myproject --changed_files src/a.py src/b.py

  # Specify custom output directory
  python main.py --repo_path ./myproject --changed_files src/a.py --output_dir ./reports
        """
    )
    
    parser.add_argument(
        '--repo_path',
        type=str,
        required=True,
        help='Path to the repository to analyze'
    )
    
    parser.add_argument(
        '--changed_files',
        type=str,
        nargs='+',
        required=True,
        help='List of changed files (space-separated)'
    )
    
    parser.add_argument(
        '--output_dir',
        type=str,
        default='./output',
        help='Directory to save output files (default: ./output)'
    )
    
    parser.add_argument(
        '--no_visualization',
        action='store_true',
        help='Skip graph visualization generation'
    )
    
    args = parser.parse_args()
    
    # Validate repository path
    repo_path = Path(args.repo_path).resolve()
    if not repo_path.exists():
        print(f"Error: Repository path does not exist: {args.repo_path}")
        sys.exit(1)
    
    if not repo_path.is_dir():
        print(f"Error: Repository path is not a directory: {args.repo_path}")
        sys.exit(1)
    
    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("\n")
    print_section_header("CODE DEPENDENCY & IMPACT ANALYZER")
    print()
    
    # Step 1: Scan repository for Python files
    print("[1/6] Scanning repository for Python files...")
    try:
        scanner = FileScanner(repo_path)
        python_files = scanner.scan()
        print(f"      Found {len(python_files)} Python files")
    except Exception as e:
        print(f"Error scanning repository: {e}")
        sys.exit(1)
    
    if len(python_files) == 0:
        print("Error: No Python files found in repository")
        sys.exit(1)
    
    # Step 2: Parse dependencies
    print("[2/6] Parsing dependencies using AST...")
    try:
        parser = DependencyParser(repo_path, python_files)
        dependency_pairs = parser.parse_all()
        print(f"      Found {len(dependency_pairs)} dependency relationships")
    except Exception as e:
        print(f"Error parsing dependencies: {e}")
        sys.exit(1)
    
    # Step 3: Build dependency graph
    print("[3/6] Building dependency graph...")
    try:
        graph = DependencyGraph()
        
        # Add all files as nodes
        for file in python_files:
            graph.add_node(file)
        
        # Add dependency edges
        graph.add_dependencies(dependency_pairs)
        
        print(f"      Graph: {graph.get_node_count()} nodes, {graph.get_edge_count()} edges")
        
        # Check for circular dependencies
        if graph.has_cycles():
            cycles = graph.get_strongly_connected_components()
            cycle_count = sum(1 for c in cycles if len(c) > 1)
            print(f"      Warning: Found {cycle_count} circular dependency group(s)")
    except Exception as e:
        print(f"Error building graph: {e}")
        sys.exit(1)
    
    # Step 4: Validate and normalize changed files
    print("[4/6] Validating changed files...")
    try:
        changed_files = []
        for file_str in args.changed_files:
            file_path = Path(file_str)
            
            # Handle both absolute and relative paths
            if not file_path.is_absolute():
                file_path = repo_path / file_path
            
            file_path = file_path.resolve()
            
            # Check if file exists in the graph
            if file_path not in graph.get_all_nodes():
                print(f"      Warning: File not found in dependency graph: {file_str}")
                print(f"      (File may not exist or may not be a Python file)")
                continue
            
            changed_files.append(file_path)
        
        if not changed_files:
            print("Error: None of the specified files were found in the dependency graph")
            sys.exit(1)
        
        print(f"      Analyzing impact of {len(changed_files)} changed file(s)")
    except Exception as e:
        print(f"Error validating changed files: {e}")
        sys.exit(1)
    
    # Step 5: Analyze impact
    print("[5/6] Analyzing impact (blast radius)...")
    try:
        analyzer = ImpactAnalyzer(graph)
        impact_report = analyzer.analyze(changed_files)
        
        print(f"      Direct impacts: {impact_report.get_direct_impact_count()} file(s)")
        print(f"      Transitive impacts: {impact_report.get_transitive_impact_count()} file(s)")
        print(f"      Total impacted: {impact_report.get_total_impacted_count()} file(s)")
        print(f"      Max dependency depth: {impact_report.max_depth}")
    except Exception as e:
        print(f"Error analyzing impact: {e}")
        sys.exit(1)
    
    # Step 6: Calculate risk score
    print("[6/6] Calculating risk score...")
    try:
        scorer = RiskScorer(total_files=len(python_files))
        risk_score = scorer.calculate_risk(impact_report)
        
        print(f"      Risk Score: {risk_score.score:.2f}/100")
        print(f"      Risk Level: {risk_score.level.value}")
    except Exception as e:
        print(f"Error calculating risk: {e}")
        sys.exit(1)
    
    print()
    
    # Generate detailed report
    print_section_header("IMPACT ANALYSIS REPORT")
    print()
    
    print_table_row("Repository", str(repo_path))
    print_table_row("Total Python Files", str(len(python_files)))
    print_table_row("Total Dependencies", str(len(dependency_pairs)))
    print()
    
    print_table_row("Changed Files", str(len(changed_files)))
    for cf in changed_files:
        print_table_row("", scanner.get_relative_path(cf), col1_width=30)
    print()
    
    print_table_row("Total Impacted Files", str(impact_report.get_total_impacted_count()))
    print_table_row("Direct Impacts", str(impact_report.get_direct_impact_count()))
    print_table_row("Transitive Impacts", str(impact_report.get_transitive_impact_count()))
    print_table_row("Max Dependency Depth", str(impact_report.max_depth))
    print()
    
    print_table_row("Risk Score", f"{risk_score.score:.2f}/100")
    print_table_row("Risk Level", risk_score.level.value)
    print_table_row("Description", RiskScorer.get_risk_description(risk_score.level))
    print()
    
    # Detailed impact breakdown
    if impact_report.get_total_impacted_count() > 0:
        print_section_header("DETAILED IMPACT BREAKDOWN")
        print()
        
        for changed_file in changed_files:
            rel_path = scanner.get_relative_path(changed_file)
            direct = impact_report.direct_impacts.get(changed_file, set())
            transitive = impact_report.transitive_impacts.get(changed_file, set())
            
            print(f"  Changed: {rel_path}")
            print(f"    Direct impacts ({len(direct)}):")
            if direct:
                for dep in sorted(direct, key=lambda x: scanner.get_relative_path(x)):
                    print(f"      - {scanner.get_relative_path(dep)}")
            else:
                print("      (none)")
            
            print(f"    Transitive impacts ({len(transitive)}):")
            if transitive:
                for dep in sorted(list(transitive)[:10], key=lambda x: scanner.get_relative_path(x)):
                    print(f"      - {scanner.get_relative_path(dep)}")
                if len(transitive) > 10:
                    print(f"      ... and {len(transitive) - 10} more")
            else:
                print("      (none)")
            print()
    
    # Save JSON report
    print_section_header("SAVING REPORTS")
    print()
    
    json_report_path = output_dir / "impact_report.json"
    summary = analyzer.get_impact_summary(impact_report, repo_path)
    summary['risk_assessment'] = risk_score.to_dict()
    
    with open(json_report_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)
    
    print(f"  JSON report saved to: {json_report_path}")
    
    # Generate visualization
    if not args.no_visualization:
        try:
            viz_path = output_dir / "dependency_graph.png"
            visualizer = GraphVisualizer(graph, repo_path)
            visualizer.visualize(str(viz_path), impact_report)
            print(f"  Visualization saved to: {viz_path}")
        except Exception as e:
            print(f"  Warning: Could not generate visualization: {e}")
    
    print()
    print_separator()
    print("  Analysis complete!")
    print_separator()
    print()


if __name__ == "__main__":
    main()

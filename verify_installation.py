#!/usr/bin/env python3
"""
Installation Verification Script

Verifies that the Code Dependency & Impact Analyzer is properly installed
and all components are working correctly.
"""

import sys
from pathlib import Path


def print_status(message, success=True):
    """Print a status message with a checkmark or X."""
    symbol = "OK" if success else "FAIL"
    print(f"  [{symbol}] {message}")


def verify_python_version():
    """Verify Python version is 3.8 or higher."""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print_status(f"Python version {version.major}.{version.minor}.{version.micro}", True)
        return True
    else:
        print_status(f"Python version {version.major}.{version.minor}.{version.micro} (requires 3.8+)", False)
        return False


def verify_dependencies():
    """Verify required packages are installed."""
    success = True
    
    try:
        import networkx
        print_status(f"networkx {networkx.__version__}", True)
    except ImportError:
        print_status("networkx (not installed)", False)
        success = False
    
    try:
        import matplotlib
        print_status(f"matplotlib {matplotlib.__version__}", True)
    except ImportError:
        print_status("matplotlib (not installed)", False)
        success = False
    
    return success


def verify_modules():
    """Verify all analyzer modules can be imported."""
    success = True
    
    modules = [
        "analyzer.file_scanner",
        "analyzer.dependency_parser",
        "analyzer.graph_builder",
        "analyzer.impact_analyzer",
        "analyzer.risk_scorer",
        "visualize.graph_visualizer",
    ]
    
    for module in modules:
        try:
            __import__(module)
            print_status(f"{module}", True)
        except ImportError as e:
            print_status(f"{module} ({e})", False)
            success = False
    
    return success


def verify_project_structure():
    """Verify project files and directories exist."""
    success = True
    
    required_files = [
        "main.py",
        "demo.py",
        "requirements.txt",
        "README.md",
        "analyzer/__init__.py",
        "analyzer/file_scanner.py",
        "analyzer/dependency_parser.py",
        "analyzer/graph_builder.py",
        "analyzer/impact_analyzer.py",
        "analyzer/risk_scorer.py",
        "visualize/__init__.py",
        "visualize/graph_visualizer.py",
    ]
    
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            print_status(f"{file_path}", True)
        else:
            print_status(f"{file_path} (missing)", False)
            success = False
    
    return success


def verify_example_project():
    """Verify example project exists."""
    success = True
    
    example_files = [
        "example_project/main.py",
        "example_project/utils/helpers.py",
        "example_project/utils/logger.py",
        "example_project/services/database.py",
        "example_project/services/auth.py",
        "example_project/api/handlers.py",
        "example_project/api/routes.py",
    ]
    
    for file_path in example_files:
        path = Path(file_path)
        if path.exists():
            print_status(f"{file_path}", True)
        else:
            print_status(f"{file_path} (missing)", False)
            success = False
    
    return success


def run_quick_test():
    """Run a quick functional test."""
    try:
        from analyzer.file_scanner import FileScanner
        from analyzer.dependency_parser import DependencyParser
        from analyzer.graph_builder import DependencyGraph
        
        # Test on example project
        repo_path = Path("example_project")
        if not repo_path.exists():
            print_status("Quick functional test (example_project not found)", False)
            return False
        
        # Scan files
        scanner = FileScanner(repo_path)
        files = scanner.scan()
        
        if len(files) == 0:
            print_status("Quick functional test (no files found)", False)
            return False
        
        # Parse dependencies
        parser = DependencyParser(repo_path, files)
        deps = parser.parse_all()
        
        # Build graph
        graph = DependencyGraph()
        for f in files:
            graph.add_node(f)
        graph.add_dependencies(deps)
        
        if graph.get_node_count() != len(files):
            print_status("Quick functional test (graph build failed)", False)
            return False
        
        print_status("Quick functional test", True)
        return True
        
    except Exception as e:
        print_status(f"Quick functional test ({e})", False)
        return False


def main():
    """Main verification routine."""
    print("\n" + "="*70)
    print("  CODE DEPENDENCY & IMPACT ANALYZER - INSTALLATION VERIFICATION")
    print("="*70 + "\n")
    
    all_success = True
    
    print("[1/6] Checking Python version...")
    if not verify_python_version():
        all_success = False
    print()
    
    print("[2/6] Checking dependencies...")
    if not verify_dependencies():
        all_success = False
        print("\n  To install dependencies, run:")
        print("    pip install -r requirements.txt\n")
    print()
    
    print("[3/6] Checking analyzer modules...")
    if not verify_modules():
        all_success = False
    print()
    
    print("[4/6] Checking project structure...")
    if not verify_project_structure():
        all_success = False
    print()
    
    print("[5/6] Checking example project...")
    if not verify_example_project():
        all_success = False
    print()
    
    print("[6/6] Running functional test...")
    if not run_quick_test():
        all_success = False
    print()
    
    print("="*70)
    if all_success:
        print("  ALL CHECKS PASSED")
        print("="*70)
        print("\n  Installation verified successfully!")
        print("\n  Next steps:")
        print("    1. Run the demo: python demo.py")
        print("    2. Read the docs: README.md")
        print("    3. Try it out: python main.py --repo_path . --changed_files main.py")
        print()
        return 0
    else:
        print("  SOME CHECKS FAILED")
        print("="*70)
        print("\n  Please fix the issues above and try again.")
        print()
        return 1


if __name__ == "__main__":
    sys.exit(main())

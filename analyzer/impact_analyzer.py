"""
Impact Analyzer Module

Computes the blast radius of code changes by analyzing dependency graph.
"""

from pathlib import Path
from typing import List, Set, Dict
from .graph_builder import DependencyGraph


class ImpactReport:
    """
    Represents the impact analysis results for a set of changed files.
    """
    
    def __init__(self, changed_files: List[Path]):
        """
        Initialize an impact report.
        
        Args:
            changed_files: List of files that were modified
        """
        self.changed_files = changed_files
        self.direct_impacts: Dict[Path, Set[Path]] = {}
        self.transitive_impacts: Dict[Path, Set[Path]] = {}
        self.all_impacted_files: Set[Path] = set()
        self.max_depth = 0
    
    def add_impact(self, changed_file: Path, direct: Set[Path], transitive: Set[Path]):
        """
        Add impact information for a changed file.
        
        Args:
            changed_file: The file that was changed
            direct: Set of directly impacted files
            transitive: Set of transitively impacted files (excluding direct)
        """
        self.direct_impacts[changed_file] = direct
        self.transitive_impacts[changed_file] = transitive
        self.all_impacted_files.update(direct)
        self.all_impacted_files.update(transitive)
    
    def set_max_depth(self, depth: int):
        """
        Set the maximum dependency depth.
        
        Args:
            depth: Maximum depth value
        """
        self.max_depth = depth
    
    def get_total_impacted_count(self) -> int:
        """
        Get the total number of unique impacted files.
        
        Returns:
            Count of impacted files
        """
        return len(self.all_impacted_files)
    
    def get_direct_impact_count(self) -> int:
        """
        Get the total number of directly impacted files.
        
        Returns:
            Count of directly impacted files
        """
        all_direct = set()
        for direct_set in self.direct_impacts.values():
            all_direct.update(direct_set)
        return len(all_direct)
    
    def get_transitive_impact_count(self) -> int:
        """
        Get the total number of transitively impacted files.
        
        Returns:
            Count of transitively impacted files
        """
        all_transitive = set()
        for transitive_set in self.transitive_impacts.values():
            all_transitive.update(transitive_set)
        return len(all_transitive)


class ImpactAnalyzer:
    """
    Analyzes the impact of code changes on a codebase.
    
    Given a dependency graph and a list of changed files, computes:
    - Direct impacts (files that directly import changed files)
    - Transitive impacts (files that transitively depend on changed files)
    - Dependency depth
    """
    
    def __init__(self, dependency_graph: DependencyGraph):
        """
        Initialize the impact analyzer.
        
        Args:
            dependency_graph: The dependency graph of the codebase
        """
        self.graph = dependency_graph
    
    def analyze(self, changed_files: List[Path]) -> ImpactReport:
        """
        Analyze the impact of changes to the given files.
        
        Args:
            changed_files: List of files that have been modified
            
        Returns:
            ImpactReport containing detailed impact analysis
            
        Raises:
            ValueError: If any changed file is not in the dependency graph
        """
        report = ImpactReport(changed_files)
        
        # Validate that all changed files exist in the graph
        all_nodes = self.graph.get_all_nodes()
        for file in changed_files:
            if file not in all_nodes:
                raise ValueError(f"File not found in dependency graph: {file}")
        
        max_depth = 0
        
        for changed_file in changed_files:
            # Get direct dependents
            direct = self.graph.get_direct_dependents(changed_file)
            
            # Get all dependents (transitive)
            all_dependents = self.graph.get_all_dependents(changed_file)
            
            # Transitive = all - direct
            transitive = all_dependents - direct
            
            report.add_impact(changed_file, direct, transitive)
            
            # Calculate max depth for this file
            depth = self.graph.get_max_depth_to_dependents(changed_file)
            if depth > max_depth:
                max_depth = depth
        
        report.set_max_depth(max_depth)
        
        return report
    
    def get_impact_summary(self, report: ImpactReport, repo_path: Path) -> Dict:
        """
        Generate a summary dictionary of the impact analysis.
        
        Args:
            report: The impact report to summarize
            repo_path: Repository root path for relative path calculation
            
        Returns:
            Dictionary containing summary information
        """
        summary = {
            "changed_files": [str(f.relative_to(repo_path)) for f in report.changed_files],
            "total_impacted_files": report.get_total_impacted_count(),
            "direct_impact_count": report.get_direct_impact_count(),
            "transitive_impact_count": report.get_transitive_impact_count(),
            "max_dependency_depth": report.max_depth,
            "impacts": {}
        }
        
        for changed_file in report.changed_files:
            rel_path = str(changed_file.relative_to(repo_path))
            direct = report.direct_impacts.get(changed_file, set())
            transitive = report.transitive_impacts.get(changed_file, set())
            
            summary["impacts"][rel_path] = {
                "direct_impacts": sorted([str(f.relative_to(repo_path)) for f in direct]),
                "transitive_impacts": sorted([str(f.relative_to(repo_path)) for f in transitive]),
                "total_impact": len(direct) + len(transitive)
            }
        
        return summary

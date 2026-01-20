"""
Graph Builder Module

Builds a directed dependency graph using NetworkX and supports traversal operations.
"""

from pathlib import Path
from typing import List, Tuple, Set, Dict
import networkx as nx


class DependencyGraph:
    """
    Represents the dependency graph of a codebase.
    
    Uses NetworkX to build and traverse a directed graph where:
    - Nodes are file paths
    - Edges represent dependencies (A -> B means A imports B)
    """
    
    def __init__(self):
        """Initialize an empty dependency graph."""
        self.graph = nx.DiGraph()
    
    def add_dependency(self, source: Path, target: Path):
        """
        Add a dependency edge to the graph.
        
        Args:
            source: The file that imports
            target: The file being imported
        """
        self.graph.add_edge(source, target)
    
    def add_dependencies(self, dependency_pairs: List[Tuple[Path, Path]]):
        """
        Add multiple dependency edges to the graph.
        
        Args:
            dependency_pairs: List of (source, target) tuples
        """
        for source, target in dependency_pairs:
            self.add_dependency(source, target)
    
    def add_node(self, file_path: Path):
        """
        Add a node to the graph (useful for files with no dependencies).
        
        Args:
            file_path: Path to the file
        """
        self.graph.add_node(file_path)
    
    def get_direct_dependents(self, file_path: Path) -> Set[Path]:
        """
        Get files that directly depend on the given file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Set of files that directly import the given file
        """
        if file_path not in self.graph:
            return set()
        
        # In a directed graph, predecessors are nodes with edges pointing to this node
        # i.e., files that import this file
        return set(self.graph.predecessors(file_path))
    
    def get_direct_dependencies(self, file_path: Path) -> Set[Path]:
        """
        Get files that the given file directly depends on.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Set of files that the given file imports
        """
        if file_path not in self.graph:
            return set()
        
        # Successors are nodes this node points to (i.e., files it imports)
        return set(self.graph.successors(file_path))
    
    def get_all_dependents(self, file_path: Path) -> Set[Path]:
        """
        Get all files that transitively depend on the given file.
        
        Uses reverse BFS to find all files that would be affected if this file changes.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Set of all files that transitively depend on this file
        """
        if file_path not in self.graph:
            return set()
        
        # Create a reverse graph to traverse dependents
        reverse_graph = self.graph.reverse()
        
        # Use BFS to find all reachable nodes
        reachable = set()
        visited = {file_path}
        queue = [file_path]
        
        while queue:
            current = queue.pop(0)
            
            for neighbor in reverse_graph.neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    reachable.add(neighbor)
                    queue.append(neighbor)
        
        return reachable
    
    def get_dependency_depth(self, file_path: Path, target: Path) -> int:
        """
        Calculate the shortest dependency path length from file_path to target.
        
        Args:
            file_path: Source file
            target: Target file
            
        Returns:
            Length of shortest path, or -1 if no path exists
        """
        if file_path not in self.graph or target not in self.graph:
            return -1
        
        try:
            # In reverse graph, find path from target to file_path
            reverse_graph = self.graph.reverse()
            path_length = nx.shortest_path_length(reverse_graph, target, file_path)
            return path_length
        except nx.NetworkXNoPath:
            return -1
    
    def get_max_depth_to_dependents(self, file_path: Path) -> int:
        """
        Get the maximum dependency depth from this file to any of its dependents.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Maximum depth, or 0 if no dependents
        """
        if file_path not in self.graph:
            return 0
        
        dependents = self.get_all_dependents(file_path)
        if not dependents:
            return 0
        
        max_depth = 0
        for dependent in dependents:
            depth = self.get_dependency_depth(file_path, dependent)
            if depth > max_depth:
                max_depth = depth
        
        return max_depth
    
    def get_node_count(self) -> int:
        """
        Get the total number of files in the graph.
        
        Returns:
            Number of nodes
        """
        return self.graph.number_of_nodes()
    
    def get_edge_count(self) -> int:
        """
        Get the total number of dependencies in the graph.
        
        Returns:
            Number of edges
        """
        return self.graph.number_of_edges()
    
    def get_all_nodes(self) -> Set[Path]:
        """
        Get all files in the graph.
        
        Returns:
            Set of all file paths
        """
        return set(self.graph.nodes())
    
    def has_cycles(self) -> bool:
        """
        Check if the dependency graph contains cycles.
        
        Returns:
            True if there are circular dependencies
        """
        try:
            nx.find_cycle(self.graph)
            return True
        except nx.NetworkXNoCycle:
            return False
    
    def get_strongly_connected_components(self) -> List[Set[Path]]:
        """
        Find strongly connected components (circular dependency groups).
        
        Returns:
            List of sets, where each set contains files in a circular dependency
        """
        return [set(component) for component in nx.strongly_connected_components(self.graph)]

"""
Graph Visualizer Module

Renders dependency graphs with highlighting for changed and impacted files.
"""

from pathlib import Path
from typing import List, Set, Optional
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
from analyzer.graph_builder import DependencyGraph
from analyzer.impact_analyzer import ImpactReport


class GraphVisualizer:
    """
    Visualizes dependency graphs with impact highlighting.
    
    Creates visual representations of the dependency graph, highlighting:
    - Changed files (in red)
    - Directly impacted files (in orange)
    - Transitively impacted files (in yellow)
    - Unaffected files (in gray)
    """
    
    # Color scheme
    COLOR_CHANGED = '#FF4444'      # Red
    COLOR_DIRECT = '#FF8C00'       # Orange
    COLOR_TRANSITIVE = '#FFD700'   # Gold
    COLOR_UNAFFECTED = '#CCCCCC'   # Gray
    COLOR_EDGE = '#999999'         # Light gray
    
    def __init__(self, dependency_graph: DependencyGraph, repo_path: Path):
        """
        Initialize the graph visualizer.
        
        Args:
            dependency_graph: The dependency graph to visualize
            repo_path: Repository root path for relative path labels
        """
        self.graph = dependency_graph
        self.repo_path = repo_path
    
    def visualize(
        self,
        output_path: str,
        impact_report: Optional[ImpactReport] = None,
        max_nodes: int = 100,
        figsize: tuple = (16, 12)
    ):
        """
        Generate and save a visualization of the dependency graph.
        
        Args:
            output_path: Path where the image should be saved
            impact_report: Optional impact report to highlight affected files
            max_nodes: Maximum number of nodes to display (for large graphs)
            figsize: Figure size in inches (width, height)
        """
        # Get the graph
        G = self.graph.graph
        
        # If graph is too large, show only relevant nodes
        if G.number_of_nodes() > max_nodes and impact_report:
            G = self._create_subgraph(G, impact_report, max_nodes)
        elif G.number_of_nodes() > max_nodes:
            # Show only the most connected nodes
            G = self._create_subgraph_by_degree(G, max_nodes)
        
        if G.number_of_nodes() == 0:
            print("Warning: Graph is empty, skipping visualization")
            return
        
        # Create figure
        fig, ax = plt.subplots(figsize=figsize)
        
        # Determine node colors
        node_colors = self._get_node_colors(G, impact_report)
        
        # Create layout
        try:
            # Try hierarchical layout for better visualization
            pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
        except:
            pos = nx.random_layout(G, seed=42)
        
        # Draw edges
        nx.draw_networkx_edges(
            G, pos,
            edge_color=self.COLOR_EDGE,
            alpha=0.3,
            arrows=True,
            arrowsize=10,
            arrowstyle='->',
            ax=ax
        )
        
        # Draw nodes
        nx.draw_networkx_nodes(
            G, pos,
            node_color=node_colors,
            node_size=500,
            alpha=0.9,
            ax=ax
        )
        
        # Draw labels with relative paths
        labels = {node: self._get_short_label(node) for node in G.nodes()}
        nx.draw_networkx_labels(
            G, pos,
            labels=labels,
            font_size=8,
            font_weight='bold',
            ax=ax
        )
        
        # Create legend
        legend_elements = [
            mpatches.Patch(color=self.COLOR_CHANGED, label='Changed Files'),
            mpatches.Patch(color=self.COLOR_DIRECT, label='Direct Impact'),
            mpatches.Patch(color=self.COLOR_TRANSITIVE, label='Transitive Impact'),
            mpatches.Patch(color=self.COLOR_UNAFFECTED, label='Unaffected')
        ]
        ax.legend(handles=legend_elements, loc='upper right', fontsize=10)
        
        # Set title
        if impact_report:
            title = f"Dependency Graph - Impact Analysis\n"
            title += f"{len(impact_report.changed_files)} changed file(s), "
            title += f"{impact_report.get_total_impacted_count()} impacted file(s)"
        else:
            title = f"Dependency Graph\n{G.number_of_nodes()} files, {G.number_of_edges()} dependencies"
        
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        ax.axis('off')
        
        # Save figure
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"Visualization saved to: {output_path}")
    
    def _get_node_colors(self, G: nx.DiGraph, impact_report: Optional[ImpactReport]) -> List[str]:
        """
        Determine the color for each node based on impact status.
        
        Args:
            G: NetworkX graph
            impact_report: Impact report (optional)
            
        Returns:
            List of color strings for each node
        """
        if not impact_report:
            return [self.COLOR_UNAFFECTED] * G.number_of_nodes()
        
        colors = []
        changed_set = set(impact_report.changed_files)
        
        # Collect all direct and transitive impacts
        all_direct = set()
        all_transitive = set()
        for direct_set in impact_report.direct_impacts.values():
            all_direct.update(direct_set)
        for transitive_set in impact_report.transitive_impacts.values():
            all_transitive.update(transitive_set)
        
        for node in G.nodes():
            if node in changed_set:
                colors.append(self.COLOR_CHANGED)
            elif node in all_direct:
                colors.append(self.COLOR_DIRECT)
            elif node in all_transitive:
                colors.append(self.COLOR_TRANSITIVE)
            else:
                colors.append(self.COLOR_UNAFFECTED)
        
        return colors
    
    def _get_short_label(self, file_path: Path) -> str:
        """
        Get a short label for a file path.
        
        Args:
            file_path: Full file path
            
        Returns:
            Shortened label for display
        """
        try:
            rel_path = file_path.relative_to(self.repo_path)
            # Show only filename if path is too long
            if len(str(rel_path)) > 30:
                return file_path.name
            return str(rel_path)
        except ValueError:
            return file_path.name
    
    def _create_subgraph(
        self,
        G: nx.DiGraph,
        impact_report: ImpactReport,
        max_nodes: int
    ) -> nx.DiGraph:
        """
        Create a subgraph containing only relevant nodes for visualization.
        
        Args:
            G: Full graph
            impact_report: Impact report
            max_nodes: Maximum nodes to include
            
        Returns:
            Subgraph with relevant nodes
        """
        # Include changed files and all impacted files
        relevant_nodes = set(impact_report.changed_files)
        relevant_nodes.update(impact_report.all_impacted_files)
        
        # If still too many, prioritize by impact
        if len(relevant_nodes) > max_nodes:
            # Keep changed files and direct impacts
            relevant_nodes = set(impact_report.changed_files)
            for direct_set in impact_report.direct_impacts.values():
                relevant_nodes.update(direct_set)
                if len(relevant_nodes) >= max_nodes:
                    break
        
        return G.subgraph(relevant_nodes).copy()
    
    def _create_subgraph_by_degree(self, G: nx.DiGraph, max_nodes: int) -> nx.DiGraph:
        """
        Create a subgraph with the most connected nodes.
        
        Args:
            G: Full graph
            max_nodes: Maximum nodes to include
            
        Returns:
            Subgraph with most connected nodes
        """
        # Sort nodes by degree (most connected first)
        nodes_by_degree = sorted(G.nodes(), key=lambda n: G.degree(n), reverse=True)
        selected_nodes = nodes_by_degree[:max_nodes]
        
        return G.subgraph(selected_nodes).copy()

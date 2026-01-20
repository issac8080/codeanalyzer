"""
Dependency Parser Module

Uses Python's AST module to extract import statements and map them to actual files.
"""

import ast
from pathlib import Path
from typing import List, Set, Tuple, Optional


class DependencyParser:
    """
    Parses Python files to extract import dependencies using AST.
    
    Maps import statements to actual file paths within the repository.
    """
    
    def __init__(self, repo_path: Path, python_files: List[Path]):
        """
        Initialize the dependency parser.
        
        Args:
            repo_path: Root path of the repository
            python_files: List of all Python files in the repository
        """
        self.repo_path = repo_path
        self.python_files = python_files
        
        # Build a mapping from module names to file paths
        self._build_module_map()
    
    def _build_module_map(self):
        """
        Build a mapping from Python module names to file paths.
        
        This allows us to resolve import statements to actual files.
        """
        self.module_to_file = {}
        
        for file_path in self.python_files:
            # Get the relative path from repo root
            try:
                rel_path = file_path.relative_to(self.repo_path)
            except ValueError:
                continue
            
            # Convert file path to module name
            # e.g., analyzer/file_scanner.py -> analyzer.file_scanner
            parts = list(rel_path.parts[:-1])  # All directories
            filename = rel_path.stem  # Filename without extension
            
            if filename != '__init__':
                parts.append(filename)
            
            module_name = '.'.join(parts)
            
            if module_name:
                self.module_to_file[module_name] = file_path
            
            # Also map partial module names for package imports
            # e.g., 'analyzer' -> analyzer/__init__.py
            for i in range(1, len(parts) + 1):
                partial_module = '.'.join(parts[:i])
                if partial_module not in self.module_to_file:
                    # Try to find __init__.py for this package
                    package_path = self.repo_path / Path(*parts[:i])
                    init_file = package_path / '__init__.py'
                    if init_file.exists() and init_file in self.python_files:
                        self.module_to_file[partial_module] = init_file
    
    def parse_file(self, file_path: Path) -> Set[Path]:
        """
        Parse a Python file and extract its dependencies.
        
        Args:
            file_path: Path to the Python file to parse
            
        Returns:
            Set of file paths that this file depends on
        """
        dependencies = set()
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source = f.read()
            
            tree = ast.parse(source, filename=str(file_path))
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    # Handle: import module
                    for alias in node.names:
                        dep_file = self._resolve_import(alias.name, file_path)
                        if dep_file:
                            dependencies.add(dep_file)
                
                elif isinstance(node, ast.ImportFrom):
                    # Handle: from module import name
                    if node.module:
                        dep_file = self._resolve_import(node.module, file_path)
                        if dep_file:
                            dependencies.add(dep_file)
        
        except (SyntaxError, UnicodeDecodeError, FileNotFoundError) as e:
            # Skip files that can't be parsed
            pass
        
        return dependencies
    
    def _resolve_import(self, module_name: str, importing_file: Path) -> Optional[Path]:
        """
        Resolve an import statement to an actual file path.
        
        Args:
            module_name: The imported module name (e.g., 'analyzer.file_scanner')
            importing_file: The file that contains the import statement
            
        Returns:
            Path to the imported file, or None if it can't be resolved
        """
        # Try absolute import first
        if module_name in self.module_to_file:
            return self.module_to_file[module_name]
        
        # Try relative import from the same directory
        importing_dir = importing_file.parent
        
        # Handle relative imports like 'from . import module'
        if module_name.startswith('.'):
            # Count leading dots
            level = len(module_name) - len(module_name.lstrip('.'))
            remaining = module_name.lstrip('.')
            
            # Go up 'level' directories
            target_dir = importing_dir
            for _ in range(level - 1):
                target_dir = target_dir.parent
            
            if remaining:
                # from .module import something
                target_file = target_dir / f"{remaining.replace('.', '/')}.py"
            else:
                # from . import something (imports from __init__.py)
                target_file = target_dir / '__init__.py'
            
            if target_file.exists() and target_file in self.python_files:
                return target_file
        
        # Try to resolve as a file in the same package
        module_parts = module_name.split('.')
        for i in range(len(module_parts), 0, -1):
            partial_name = '.'.join(module_parts[:i])
            if partial_name in self.module_to_file:
                return self.module_to_file[partial_name]
        
        return None
    
    def parse_all(self) -> List[Tuple[Path, Path]]:
        """
        Parse all Python files and extract all dependency pairs.
        
        Returns:
            List of tuples (source_file, dependency_file) representing edges in the dependency graph
        """
        dependency_pairs = []
        
        for file_path in self.python_files:
            dependencies = self.parse_file(file_path)
            for dep in dependencies:
                dependency_pairs.append((file_path, dep))
        
        return dependency_pairs

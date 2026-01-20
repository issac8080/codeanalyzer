"""
File Scanner Module

Discovers all Python files in a repository and normalizes their paths.
"""

import os
from pathlib import Path
from typing import List, Set


class FileScanner:
    """
    Scans a repository directory to discover Python source files.
    
    Excludes common non-source directories like virtual environments,
    build artifacts, and hidden directories.
    """
    
    # Directories to exclude from scanning
    EXCLUDED_DIRS = {
        '__pycache__',
        '.git',
        '.svn',
        '.hg',
        'venv',
        'env',
        '.venv',
        '.env',
        'node_modules',
        'build',
        'dist',
        '.tox',
        '.pytest_cache',
        '.mypy_cache',
        'site-packages',
    }
    
    def __init__(self, repo_path: str):
        """
        Initialize the file scanner.
        
        Args:
            repo_path: Root path of the repository to scan
            
        Raises:
            ValueError: If repo_path does not exist or is not a directory
        """
        self.repo_path = Path(repo_path).resolve()
        
        if not self.repo_path.exists():
            raise ValueError(f"Repository path does not exist: {repo_path}")
        
        if not self.repo_path.is_dir():
            raise ValueError(f"Repository path is not a directory: {repo_path}")
    
    def scan(self) -> List[Path]:
        """
        Recursively scan the repository for Python files.
        
        Returns:
            List of absolute Path objects for all discovered Python files
        """
        python_files = []
        
        for root, dirs, files in os.walk(self.repo_path):
            # Remove excluded directories from the search
            dirs[:] = [d for d in dirs if d not in self.EXCLUDED_DIRS and not d.startswith('.')]
            
            for file in files:
                if file.endswith('.py'):
                    file_path = Path(root) / file
                    python_files.append(file_path.resolve())
        
        return sorted(python_files)
    
    def normalize_path(self, file_path: str) -> Path:
        """
        Normalize a file path relative to the repository root.
        
        Args:
            file_path: Path to normalize (can be absolute or relative)
            
        Returns:
            Absolute Path object
            
        Raises:
            ValueError: If the file is not within the repository
        """
        path = Path(file_path).resolve()
        
        # Check if the file is within the repository
        try:
            path.relative_to(self.repo_path)
        except ValueError:
            raise ValueError(f"File {file_path} is not within repository {self.repo_path}")
        
        return path
    
    def get_relative_path(self, file_path: Path) -> str:
        """
        Get the relative path of a file from the repository root.
        
        Args:
            file_path: Absolute path to the file
            
        Returns:
            String representation of the relative path
        """
        try:
            return str(file_path.relative_to(self.repo_path))
        except ValueError:
            return str(file_path)

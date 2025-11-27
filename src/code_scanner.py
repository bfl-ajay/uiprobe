"""Code scanner to discover routes, pages, and components."""
import ast
import re
from pathlib import Path
from typing import List, Dict, Set, Optional
from bs4 import BeautifulSoup
import json
from src.utils.logger import setup_logger
from src.utils.config_loader import ConfigLoader

logger = setup_logger()


class CodeScanner:
    """Scan codebase to discover routes, pages, and components."""
    
    def __init__(self, config: ConfigLoader):
        self.config = config
        self.exclude_patterns = config.get("analysis.exclude_patterns", [])
        self.frameworks = config.get("analysis.frameworks", [])
        self.routes: List[Dict] = []
        self.pages: List[Dict] = []
        self.components: List[Dict] = []
    
    def scan_repository(self, repo_path: Path) -> Dict:
        """
        Scan the entire repository for routes, pages, and components.
        
        Args:
            repo_path: Path to the repository
            
        Returns:
            Dictionary with discovered routes, pages, and components
        """
        logger.info(f"Scanning repository: {repo_path}")
        
        self.routes = []
        self.pages = []
        self.components = []
        
        # Detect framework
        framework = self._detect_framework(repo_path)
        logger.info(f"Detected framework: {framework}")
        
        # Scan based on framework
        if framework == "django":
            self._scan_django(repo_path)
        elif framework == "flask":
            self._scan_flask(repo_path)
        elif framework == "fastapi":
            self._scan_fastapi(repo_path)
        elif framework == "react":
            self._scan_react(repo_path)
        elif framework == "vue":
            self._scan_vue(repo_path)
        elif framework == "angular":
            self._scan_angular(repo_path)
        else:
            # Generic scan
            self._scan_generic(repo_path)
        
        # Find HTML files
        self._scan_html_files(repo_path)
        
        return {
            "framework": framework,
            "routes": self.routes,
            "pages": self.pages,
            "components": self.components,
            "total_routes": len(self.routes),
            "total_pages": len(self.pages),
            "total_components": len(self.components)
        }
    
    def _should_exclude(self, file_path: Path) -> bool:
        """Check if file should be excluded from scanning."""
        path_str = str(file_path)
        for pattern in self.exclude_patterns:
            if pattern.replace('**/', '') in path_str or path_str.endswith(pattern.replace('**/', '')):
                return True
        return False
    
    def _detect_framework(self, repo_path: Path) -> str:
        """Detect the web framework used in the repository."""
        # Check for package.json (React, Vue, Angular)
        if (repo_path / "package.json").exists():
            try:
                with open(repo_path / "package.json") as f:
                    pkg = json.load(f)
                    deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
                    if "react" in deps:
                        return "react"
                    elif "vue" in deps:
                        return "vue"
                    elif "@angular/core" in deps:
                        return "angular"
            except:
                pass
        
        # Check for requirements.txt or setup.py (Python frameworks)
        if (repo_path / "requirements.txt").exists() or (repo_path / "setup.py").exists():
            if (repo_path / "manage.py").exists():
                return "django"
            elif (repo_path / "app.py").exists() or (repo_path / "application.py").exists():
                # Check for Flask imports
                for py_file in repo_path.rglob("*.py"):
                    if not self._should_exclude(py_file):
                        try:
                            content = py_file.read_text()
                            if "from flask import" in content or "import flask" in content:
                                return "flask"
                            if "from fastapi import" in content or "import fastapi" in content:
                                return "fastapi"
                        except:
                            continue
        
        return "generic"
    
    def _scan_django(self, repo_path: Path) -> None:
        """Scan Django project for URLs and views."""
        # Find urls.py files
        for urls_file in repo_path.rglob("urls.py"):
            if not self._should_exclude(urls_file):
                try:
                    content = urls_file.read_text()
                    # Extract URL patterns
                    patterns = re.findall(r"path\(['\"]([^'\"]+)['\"]", content)
                    for pattern in patterns:
                        self.routes.append({
                            "path": pattern,
                            "file": str(urls_file.relative_to(repo_path)),
                            "type": "django_route"
                        })
                except Exception as e:
                    logger.debug(f"Error scanning {urls_file}: {e}")
    
    def _scan_flask(self, repo_path: Path) -> None:
        """Scan Flask project for routes."""
        for py_file in repo_path.rglob("*.py"):
            if not self._should_exclude(py_file):
                try:
                    content = py_file.read_text()
                    # Find @app.route decorators
                    routes = re.findall(r"@app\.route\(['\"]([^'\"]+)['\"]", content)
                    for route in routes:
                        self.routes.append({
                            "path": route,
                            "file": str(py_file.relative_to(repo_path)),
                            "type": "flask_route"
                        })
                except Exception as e:
                    logger.debug(f"Error scanning {py_file}: {e}")
    
    def _scan_fastapi(self, repo_path: Path) -> None:
        """Scan FastAPI project for routes."""
        for py_file in repo_path.rglob("*.py"):
            if not self._should_exclude(py_file):
                try:
                    content = py_file.read_text()
                    # Find @app.get, @app.post, etc.
                    routes = re.findall(r"@app\.(get|post|put|delete|patch)\(['\"]([^'\"]+)['\"]", content)
                    for method, route in routes:
                        self.routes.append({
                            "path": route,
                            "method": method.upper(),
                            "file": str(py_file.relative_to(repo_path)),
                            "type": "fastapi_route"
                        })
                except Exception as e:
                    logger.debug(f"Error scanning {py_file}: {e}")
    
    def _scan_react(self, repo_path: Path) -> None:
        """Scan React project for routes and components."""
        # Look for React Router
        for js_file in repo_path.rglob("*.{js,jsx,ts,tsx}"):
            if not self._should_exclude(js_file):
                try:
                    content = js_file.read_text()
                    # Find Route components
                    routes = re.findall(r"<Route\s+path=['\"]([^'\"]+)['\"]", content)
                    for route in routes:
                        self.routes.append({
                            "path": route,
                            "file": str(js_file.relative_to(repo_path)),
                            "type": "react_route"
                        })
                    
                    # Find component definitions
                    components = re.findall(r"(?:function|const|class)\s+(\w+)\s*(?:extends|\(|=)", content)
                    for component in components:
                        if component[0].isupper():  # React components start with uppercase
                            self.components.append({
                                "name": component,
                                "file": str(js_file.relative_to(repo_path)),
                                "type": "react_component"
                            })
                except Exception as e:
                    logger.debug(f"Error scanning {js_file}: {e}")
    
    def _scan_vue(self, repo_path: Path) -> None:
        """Scan Vue project for routes and components."""
        # Look for Vue Router
        for js_file in repo_path.rglob("*.{js,ts}"):
            if not self._should_exclude(js_file):
                try:
                    content = js_file.read_text()
                    routes = re.findall(r"path:\s*['\"]([^'\"]+)['\"]", content)
                    for route in routes:
                        self.routes.append({
                            "path": route,
                            "file": str(js_file.relative_to(repo_path)),
                            "type": "vue_route"
                        })
                except Exception as e:
                    logger.debug(f"Error scanning {js_file}: {e}")
        
        # Find Vue components
        for vue_file in repo_path.rglob("*.vue"):
            if not self._should_exclude(vue_file):
                self.components.append({
                    "name": vue_file.stem,
                    "file": str(vue_file.relative_to(repo_path)),
                    "type": "vue_component"
                })
    
    def _scan_angular(self, repo_path: Path) -> None:
        """Scan Angular project for routes."""
        # Look for routing modules
        for ts_file in repo_path.rglob("*.ts"):
            if not self._should_exclude(ts_file):
                try:
                    content = ts_file.read_text()
                    routes = re.findall(r"path:\s*['\"]([^'\"]+)['\"]", content)
                    for route in routes:
                        self.routes.append({
                            "path": route,
                            "file": str(ts_file.relative_to(repo_path)),
                            "type": "angular_route"
                        })
                except Exception as e:
                    logger.debug(f"Error scanning {ts_file}: {e}")
    
    def _scan_generic(self, repo_path: Path) -> None:
        """Generic scan for any web project."""
        # Look for common route patterns
        for file in repo_path.rglob("*"):
            if not self._should_exclude(file) and file.is_file():
                try:
                    content = file.read_text(errors='ignore')
                    # Look for common URL patterns
                    urls = re.findall(r"['\"]/([^'\"]+)['\"]", content)
                    for url in urls[:10]:  # Limit to avoid too many false positives
                        if url.startswith(('api/', 'page/', 'route/', '/')):
                            self.routes.append({
                                "path": url,
                                "file": str(file.relative_to(repo_path)),
                                "type": "generic_route"
                            })
                except:
                    continue
    
    def _scan_html_files(self, repo_path: Path) -> None:
        """Scan HTML files to discover pages."""
        for html_file in repo_path.rglob("*.html"):
            if not self._should_exclude(html_file):
                try:
                    soup = BeautifulSoup(html_file.read_text(), 'html.parser')
                    title = soup.find('title')
                    self.pages.append({
                        "path": str(html_file.relative_to(repo_path)),
                        "title": title.text if title else html_file.stem,
                        "type": "html_page"
                    })
                except Exception as e:
                    logger.debug(f"Error scanning HTML file {html_file}: {e}")


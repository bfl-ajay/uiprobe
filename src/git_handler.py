"""Git repository handler for cloning and accessing repositories."""
import os
import shutil
from pathlib import Path
from typing import Optional
from git import Repo, GitCommandError
from src.utils.logger import setup_logger
from src.utils.config_loader import ConfigLoader

logger = setup_logger()


class GitHandler:
    """Handle Git repository operations."""
    
    def __init__(self, config: ConfigLoader):
        self.config = config
        self.clone_dir = Path(config.get("git.clone_directory", "./repositories"))
        self.clone_dir.mkdir(parents=True, exist_ok=True)
        self.timeout = config.get("git.timeout", 300)
    
    def clone_repository(self, repo_url: str, branch: Optional[str] = None) -> Path:
        """
        Clone a Git repository.
        
        Args:
            repo_url: URL of the Git repository
            branch: Optional branch name to checkout
            
        Returns:
            Path to the cloned repository
        """
        try:
            # Extract repo name from URL
            repo_name = repo_url.split('/')[-1].replace('.git', '')
            repo_path = self.clone_dir / repo_name
            
            # Remove existing clone if exists
            if repo_path.exists():
                logger.warning(f"Repository {repo_name} already exists. Removing...")
                shutil.rmtree(repo_path)
            
            logger.info(f"Cloning repository: {repo_url}")
            
            # Clone repository
            if branch:
                repo = Repo.clone_from(repo_url, str(repo_path), branch=branch, depth=1)
            else:
                repo = Repo.clone_from(repo_url, str(repo_path), depth=1)
            
            logger.info(f"Successfully cloned repository to: {repo_path}")
            return repo_path
            
        except GitCommandError as e:
            logger.error(f"Git error while cloning: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error cloning repository: {str(e)}")
            raise
    
    def get_repository_info(self, repo_path: Path) -> dict:
        """
        Get information about the repository.
        
        Args:
            repo_path: Path to the repository
            
        Returns:
            Dictionary with repository information
        """
        try:
            repo = Repo(str(repo_path))
            return {
                "url": repo.remotes.origin.url if repo.remotes else "local",
                "branch": repo.active_branch.name,
                "commit": repo.head.commit.hexsha,
                "commit_message": repo.head.commit.message.strip(),
                "author": repo.head.commit.author.name,
                "date": repo.head.commit.committed_datetime.isoformat()
            }
        except Exception as e:
            logger.error(f"Error getting repository info: {str(e)}")
            return {}
    
    def cleanup(self, repo_path: Path) -> None:
        """Remove cloned repository."""
        try:
            if repo_path.exists():
                shutil.rmtree(repo_path)
                logger.info(f"Cleaned up repository: {repo_path}")
        except Exception as e:
            logger.error(f"Error cleaning up repository: {str(e)}")


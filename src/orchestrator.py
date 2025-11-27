"""Main orchestrator to coordinate all components."""
import asyncio
from pathlib import Path
from typing import Optional
from src.git_handler import GitHandler
from src.code_scanner import CodeScanner
from src.ui_tester import UITester
from src.ai_analyzer import AIAnalyzer
from src.report_generator import ReportGenerator
from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logger

logger = setup_logger()


class AutomationOrchestrator:
    """Main orchestrator for the automation system."""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = ConfigLoader(config_path)
        self.git_handler = GitHandler(self.config)
        self.code_scanner = CodeScanner(self.config)
        self.ui_tester = UITester(self.config)
        self.ai_analyzer = AIAnalyzer(self.config)
        self.report_generator = ReportGenerator(self.config)
    
    async def run_full_automation(self, repo_url: str, base_url: str, 
                                  branch: Optional[str] = None) -> dict:
        """
        Run the complete automation process.
        
        Args:
            repo_url: Git repository URL
            base_url: Base URL of the application to test
            branch: Optional branch name
            
        Returns:
            Dictionary with complete results and report paths
        """
        logger.info("=" * 80)
        logger.info("Starting AI UI Testing Automation System")
        logger.info("=" * 80)
        
        repo_path = None
        try:
            # Step 1: Clone repository
            logger.info("\n[Step 1/5] Cloning repository...")
            repo_path = self.git_handler.clone_repository(repo_url, branch)
            repo_info = self.git_handler.get_repository_info(repo_path)
            logger.info(f"Repository cloned successfully: {repo_info.get('branch', 'N/A')}")
            
            # Step 2: Scan code
            logger.info("\n[Step 2/5] Scanning codebase...")
            code_scan_results = self.code_scanner.scan_repository(repo_path)
            logger.info(f"Found {code_scan_results['total_routes']} routes and "
                       f"{code_scan_results['total_pages']} pages")
            
            # Step 3: Test UI
            logger.info("\n[Step 3/5] Testing user interfaces...")
            await self.ui_tester.initialize()
            
            # Get routes to test
            routes_to_test = code_scan_results.get("routes", [])
            if not routes_to_test:
                # If no routes found, test the base URL
                routes_to_test = [{"path": "/", "type": "base"}]
            
            test_results = await self.ui_tester.test_routes(base_url, routes_to_test)
            logger.info(f"Completed testing {len(test_results)} routes")
            
            await self.ui_tester.cleanup()
            
            # Step 4: AI Analysis
            logger.info("\n[Step 4/5] Analyzing results with AI...")
            analysis_results = self.ai_analyzer.analyze_test_results(
                test_results, code_scan_results
            )
            logger.info(f"Analysis complete: {analysis_results['summary']['total_bugs']} bugs, "
                       f"{analysis_results['summary']['total_errors']} errors, "
                       f"{analysis_results['summary']['total_suggestions']} suggestions")
            
            # Step 5: Generate reports
            logger.info("\n[Step 5/5] Generating reports...")
            report_paths = self.report_generator.generate_report(
                analysis_results, test_results, code_scan_results, repo_info
            )
            
            logger.info("\n" + "=" * 80)
            logger.info("Automation completed successfully!")
            logger.info("=" * 80)
            logger.info(f"Reports generated:")
            for format_type, path in report_paths.items():
                logger.info(f"  - {format_type.upper()}: {path}")
            
            return {
                "success": True,
                "repository": repo_info,
                "code_scan": code_scan_results,
                "test_results": test_results,
                "analysis": analysis_results,
                "reports": report_paths
            }
            
        except Exception as e:
            logger.error(f"Error during automation: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
        
        finally:
            # Cleanup
            if repo_path and repo_path.exists():
                # Optionally cleanup cloned repo (comment out if you want to keep it)
                # self.git_handler.cleanup(repo_path)
                pass
    
    def run(self, repo_url: str, base_url: str, branch: Optional[str] = None) -> dict:
        """
        Synchronous wrapper for run_full_automation.
        
        Args:
            repo_url: Git repository URL
            base_url: Base URL of the application to test
            branch: Optional branch name
            
        Returns:
            Dictionary with complete results and report paths
        """
        return asyncio.run(self.run_full_automation(repo_url, base_url, branch))


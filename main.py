"""Main entry point for AI UI Testing Automation System."""
import os
import sys
import argparse
from pathlib import Path
from dotenv import load_dotenv
import requests
from src.orchestrator import AutomationOrchestrator
from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logger

# Load environment variables
load_dotenv()

logger = setup_logger()


def main():
    """Main function to run the automation system."""
    parser = argparse.ArgumentParser(
        description="AI-Powered UI Testing Automation System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --repo https://github.com/user/repo.git --base-url http://localhost:8000
  python main.py --repo https://github.com/user/repo.git --base-url https://example.com --branch develop
  python main.py --repo https://github.com/user/repo.git --base-url http://localhost:3000 --config custom_config.yaml
        """
    )
    
    parser.add_argument(
        "--repo",
        required=True,
        help="Git repository URL (e.g., https://github.com/user/repo.git)"
    )
    
    parser.add_argument(
        "--base-url",
        required=True,
        help="Base URL of the application to test (e.g., http://localhost:8000)"
    )
    
    parser.add_argument(
        "--branch",
        default=None,
        help="Git branch to checkout (default: default branch)"
    )
    
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to configuration file (default: config.yaml)"
    )
    
    parser.add_argument(
        "--keep-repo",
        action="store_true",
        help="Keep cloned repository after testing (default: cleanup)"
    )
    
    args = parser.parse_args()
    
    # Check AI provider configuration
    config = ConfigLoader(args.config)
    provider = config.get("ai.provider", "huggingface")
    
    if provider == "openai":
        # Only check API key if using OpenAI
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            logger.error("OpenAI API key not found!")
            logger.error("Please set OPENAI_API_KEY environment variable or use HuggingFace (inbuilt)")
            logger.error("You can create a .env file with: OPENAI_API_KEY=your_key_here")
            sys.exit(1)
    elif provider == "huggingface":
        logger.info("Using HuggingFace Transformers (inbuilt AI solution)")
    
    # Check if config file exists
    if not Path(args.config).exists():
        logger.warning(f"Config file {args.config} not found. Using defaults.")
    
    try:
        # Initialize orchestrator
        orchestrator = AutomationOrchestrator(config_path=args.config)
        
        # Run automation
        logger.info(f"Repository: {args.repo}")
        logger.info(f"Base URL: {args.base_url}")
        if args.branch:
            logger.info(f"Branch: {args.branch}")
        
        results = orchestrator.run(
            repo_url=args.repo,
            base_url=args.base_url,
            branch=args.branch
        )
        
        if results.get("success"):
            logger.info("\n✅ Automation completed successfully!")
            logger.info(f"📊 Health Score: {results['analysis']['summary']['overall_health_score']}/100")
            logger.info(f"🐛 Bugs: {results['analysis']['summary']['total_bugs']}")
            logger.info(f"❌ Errors: {results['analysis']['summary']['total_errors']}")
            logger.info(f"💡 Suggestions: {results['analysis']['summary']['total_suggestions']}")
            
            if results.get("reports"):
                logger.info("\n📄 Reports generated:")
                for format_type, path in results["reports"].items():
                    logger.info(f"   {format_type.upper()}: {path}")
            
            sys.exit(0)
        else:
            logger.error(f"\n❌ Automation failed: {results.get('error', 'Unknown error')}")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("\n\n⚠️  Automation interrupted by user")
        sys.exit(130)
    except Exception as e:
        logger.error(f"\n❌ Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()


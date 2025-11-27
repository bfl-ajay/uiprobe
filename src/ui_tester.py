"""UI testing automation engine using Playwright."""
import asyncio
from pathlib import Path
from typing import List, Dict, Optional
from playwright.async_api import async_playwright, Page, Browser, BrowserContext
from src.utils.logger import setup_logger
from src.utils.config_loader import ConfigLoader

logger = setup_logger()


class UITester:
    """Automated UI testing engine."""
    
    def __init__(self, config: ConfigLoader):
        self.config = config
        self.browser_type = config.get("testing.browser", "chromium")
        self.headless = config.get("testing.headless", True)
        # Ensure timeout is always an integer, default to 30000 if None
        timeout_value = config.get("testing.timeout", 30000)
        self.timeout = timeout_value if timeout_value is not None else 30000
        self.viewport = config.get("testing.viewport", {"width": 1920, "height": 1080})
        self.screenshot = config.get("testing.screenshot", True)
        self.video = config.get("testing.video", False)
        self.wait_for_network_idle = config.get("testing.wait_for_network_idle", True)
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
    
    async def initialize(self) -> None:
        """Initialize browser and context."""
        self.playwright = await async_playwright().start()
        
        # Select browser
        if self.browser_type == "chromium":
            browser_launcher = self.playwright.chromium
        elif self.browser_type == "firefox":
            browser_launcher = self.playwright.firefox
        elif self.browser_type == "webkit":
            browser_launcher = self.playwright.webkit
        else:
            browser_launcher = self.playwright.chromium
        
        # Launch browser
        self.browser = await browser_launcher.launch(headless=self.headless)
        
        # Create context
        context_options = {
            "viewport": self.viewport,
            "record_video_dir": "./videos" if self.video else None,
        }
        self.context = await self.browser.new_context(**context_options)
        
        logger.info(f"Initialized {self.browser_type} browser")
    
    async def cleanup(self) -> None:
        """Clean up browser resources."""
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()
        logger.info("Cleaned up browser resources")
    
    async def test_page(self, url: str, route_info: Dict = None) -> Dict:
        """
        Test a single page/route.
        
        Args:
            url: URL to test
            route_info: Additional information about the route
            
        Returns:
            Dictionary with test results
        """
        if not self.context:
            await self.initialize()
        
        page = await self.context.new_page()
        results = {
            "url": url,
            "route_info": route_info or {},
            "status": "unknown",
            "errors": [],
            "warnings": [],
            "console_errors": [],
            "network_errors": [],
            "accessibility_issues": [],
            "performance_metrics": {},
            "screenshot_path": None,
            "load_time": None,
            "elements_found": 0,
            "interactive_elements": []
        }
        
        try:
            # Set up console error listener with error handling
            console_errors = []
            def handle_console(msg):
                try:
                    if msg.type == "error":
                        console_errors.append({
                            "type": msg.type,
                            "text": getattr(msg, 'text', str(msg)),
                            "location": str(msg.location) if hasattr(msg, 'location') and msg.location else None
                        })
                except Exception as e:
                    logger.debug(f"Error in console handler: {e}")
            page.on("console", handle_console)
            
            # Set up page error listener with error handling
            page_errors = []
            def handle_page_error(error):
                try:
                    page_errors.append({
                        "message": str(error),
                        "stack": getattr(error, 'stack', None) if hasattr(error, 'stack') else None
                    })
                except Exception as e:
                    logger.debug(f"Error in page error handler: {e}")
            page.on("pageerror", handle_page_error)
            
            # Set up network error listener with error handling
            network_errors = []
            def handle_network_error(request):
                try:
                    failure_text = None
                    if hasattr(request, 'failure') and request.failure:
                        failure_text = getattr(request.failure, 'error_text', str(request.failure))
                    
                    network_errors.append({
                        "url": getattr(request, 'url', 'unknown'),
                        "method": getattr(request, 'method', 'unknown'),
                        "failure": failure_text
                    })
                except Exception as e:
                    logger.debug(f"Error in network error handler: {e}")
            page.on("requestfailed", handle_network_error)
            
            # Add error handler for unhandled exceptions in event listeners
            def handle_error(error):
                try:
                    logger.debug(f"Unhandled error in page event: {error}")
                except:
                    pass
            page.on("error", handle_error)
            
            # Navigate to page
            start_time = asyncio.get_event_loop().time()
            
            # Ensure timeout is not None
            timeout_value = self.timeout if self.timeout is not None else 30000
            
            try:
                if self.wait_for_network_idle:
                    await page.goto(url, wait_until="networkidle", timeout=timeout_value)
                else:
                    await page.goto(url, wait_until="load", timeout=timeout_value)
            except Exception as e:
                results["status"] = "failed"
                results["errors"].append({
                    "type": "navigation_error",
                    "message": str(e)
                })
                logger.error(f"Failed to navigate to {url}: {e}")
                await page.close()
                return results
            
            # Calculate load time safely
            if start_time is not None:
                load_time = (asyncio.get_event_loop().time() - start_time) * 1000
            else:
                load_time = 0
            results["load_time"] = load_time
            results["status"] = "success"
            
            # Collect console errors
            results["console_errors"] = console_errors
            
            # Collect page errors
            results["errors"].extend(page_errors)
            
            # Collect network errors
            results["network_errors"] = network_errors
            
            # Get performance metrics
            performance = await page.evaluate("""() => {
                const perf = window.performance;
                const timing = perf.timing;
                return {
                    domContentLoaded: timing.domContentLoadedEventEnd - timing.navigationStart,
                    loadComplete: timing.loadEventEnd - timing.navigationStart,
                    firstPaint: perf.getEntriesByType('paint')[0]?.startTime || 0,
                    firstContentfulPaint: perf.getEntriesByType('paint')[1]?.startTime || 0
                };
            }""")
            results["performance_metrics"] = performance
            
            # Count elements
            element_counts = await page.evaluate("""() => {
                return {
                    total: document.querySelectorAll('*').length,
                    buttons: document.querySelectorAll('button, [role="button"]').length,
                    links: document.querySelectorAll('a').length,
                    inputs: document.querySelectorAll('input, textarea, select').length,
                    images: document.querySelectorAll('img').length,
                    forms: document.querySelectorAll('form').length
                };
            }""")
            results["elements_found"] = element_counts.get("total", 0)
            results["interactive_elements"] = {
                "buttons": element_counts.get("buttons", 0),
                "links": element_counts.get("links", 0),
                "inputs": element_counts.get("inputs", 0),
                "images": element_counts.get("images", 0),
                "forms": element_counts.get("forms", 0)
            }
            
            # Check for common issues
            issues = await self._check_common_issues(page)
            results["warnings"].extend(issues)
            
            # Take screenshot if enabled
            if self.screenshot:
                screenshot_dir = Path("./screenshots")
                screenshot_dir.mkdir(parents=True, exist_ok=True)
                safe_url = url.replace("://", "_").replace("/", "_").replace(":", "_")[:100]
                screenshot_path = screenshot_dir / f"{safe_url}.png"
                await page.screenshot(path=str(screenshot_path), full_page=True)
                results["screenshot_path"] = str(screenshot_path)
            
            logger.info(f"Successfully tested {url} (load time: {load_time:.2f}ms)")
            
        except Exception as e:
            results["status"] = "error"
            results["errors"].append({
                "type": "test_error",
                "message": str(e)
            })
            logger.error(f"Error testing {url}: {e}", exc_info=True)
        
        finally:
            try:
                # Remove all event listeners before closing
                page.remove_all_listeners("console")
                page.remove_all_listeners("pageerror")
                page.remove_all_listeners("requestfailed")
                page.remove_all_listeners("error")
            except Exception as cleanup_error:
                logger.debug(f"Error removing listeners: {cleanup_error}")
            
            try:
                await page.close()
            except Exception as close_error:
                logger.debug(f"Error closing page: {close_error}")
        
        return results
    
    async def _check_common_issues(self, page: Page) -> List[Dict]:
        """Check for common UI issues."""
        issues = []
        
        try:
            # Check for missing alt text on images
            images_without_alt = await page.evaluate("""() => {
                const images = Array.from(document.querySelectorAll('img'));
                return images.filter(img => !img.alt || img.alt.trim() === '').length;
            }""")
            if images_without_alt and images_without_alt > 0:
                issues.append({
                    "type": "accessibility",
                    "severity": "medium",
                    "message": f"{images_without_alt} images without alt text",
                    "category": "accessibility_violations"
                })
            
            # Check for empty buttons
            empty_buttons = await page.evaluate("""() => {
                const buttons = Array.from(document.querySelectorAll('button'));
                return buttons.filter(btn => !btn.textContent.trim() && !btn.getAttribute('aria-label')).length;
            }""")
            if empty_buttons and empty_buttons > 0:
                issues.append({
                    "type": "accessibility",
                    "severity": "high",
                    "message": f"{empty_buttons} buttons without text or aria-label",
                    "category": "accessibility_violations"
                })
            
            # Check for broken links (404s)
            broken_links = await page.evaluate("""() => {
                const links = Array.from(document.querySelectorAll('a[href]'));
                return links.filter(link => {
                    const href = link.getAttribute('href');
                    return href && (href.startsWith('#') || href.startsWith('javascript:'));
                }).length;
            }""")
            
            # Check for form without labels
            forms_without_labels = await page.evaluate("""() => {
                const forms = Array.from(document.querySelectorAll('form'));
                let count = 0;
                forms.forEach(form => {
                    const inputs = form.querySelectorAll('input, textarea, select');
                    inputs.forEach(input => {
                        if (!input.labels || input.labels.length === 0) {
                            if (!input.getAttribute('aria-label') && !input.getAttribute('placeholder')) {
                                count++;
                            }
                        }
                    });
                });
                return count;
            }""")
            if forms_without_labels and forms_without_labels > 0:
                issues.append({
                    "type": "accessibility",
                    "severity": "high",
                    "message": f"{forms_without_labels} form inputs without labels",
                    "category": "accessibility_violations"
                })
            
        except Exception as e:
            logger.debug(f"Error checking common issues: {e}")
        
        return issues
    
    async def test_routes(self, base_url: str, routes: List[Dict]) -> List[Dict]:
        """
        Test multiple routes.
        
        Args:
            base_url: Base URL of the application
            routes: List of route dictionaries
            
        Returns:
            List of test results
        """
        results = []
        
        for route in routes:
            route_path = route.get("path", "")
            if not route_path.startswith("/"):
                route_path = "/" + route_path
            
            full_url = base_url.rstrip("/") + route_path
            
            logger.info(f"Testing route: {full_url}")
            result = await self.test_page(full_url, route)
            results.append(result)
        
        return results


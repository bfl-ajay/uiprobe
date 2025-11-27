"""AI-powered analysis engine for bug detection and suggestions."""
import os
import json
import requests
from typing import List, Dict, Optional
from src.utils.logger import setup_logger
from src.utils.config_loader import ConfigLoader

logger = setup_logger()


class AIAnalyzer:
    """AI-powered code and test result analyzer with local model support."""
    
    def __init__(self, config: ConfigLoader):
        self.config = config
        self.provider = config.get("ai.provider", "huggingface")
        self.model = config.get("ai.model", "deepseek-ai/deepseek-coder-6.7b-instruct")
        self.temperature = config.get("ai.temperature", 0.3)
        self.max_tokens = config.get("ai.max_tokens", 4000)
        
        # Initialize AI client based on provider
        if self.provider == "huggingface":
            self._init_huggingface()
        elif self.provider == "openai":
            # Keep OpenAI support for backward compatibility
            try:
                from openai import OpenAI
                api_key = os.getenv(config.get("ai.api_key_env", "OPENAI_API_KEY"))
                if not api_key:
                    logger.warning("OpenAI API key not found, falling back to HuggingFace (inbuilt)")
                    self.provider = "huggingface"
                    self._init_huggingface()
                else:
                    self.client = OpenAI(api_key=api_key)
                    self.client_type = "openai"
            except ImportError:
                logger.warning("OpenAI package not installed, using HuggingFace (inbuilt)")
                self.provider = "huggingface"
                self._init_huggingface()
        else:
            logger.warning(f"Unknown provider {self.provider}, defaulting to HuggingFace (inbuilt)")
            self.provider = "huggingface"
            self._init_huggingface()
    
    def _init_huggingface(self) -> None:
        """Initialize HuggingFace transformers client."""
        self.client_type = "huggingface"
        try:
            from transformers import AutoTokenizer, AutoModelForCausalLM
            import torch
            
            logger.info(f"Loading HuggingFace model: {self.model}")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model)
            self.hf_model = AutoModelForCausalLM.from_pretrained(
                self.model,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else "cpu"
            )
            logger.info("HuggingFace model loaded successfully")
        except ImportError as e:
            error_msg = str(e)
            if "_regex" in error_msg or "regex" in error_msg.lower():
                logger.error("regex DLL import error detected. This is a Windows permission issue.")
                logger.error("Try: pip uninstall regex -y && pip install regex --no-cache-dir")
                logger.error("Or: Close all Python processes and try again")
                raise RuntimeError(f"regex DLL import failed. Try reinstalling regex: {e}")
            logger.error(f"transformers or torch not installed. Install with: pip install transformers torch")
            raise
        except Exception as e:
            error_msg = str(e)
            if "_regex" in error_msg or "regex" in error_msg.lower() or "DLL" in error_msg:
                logger.error("regex DLL error detected. This is a Windows permission issue.")
                logger.error("Solutions:")
                logger.error("1. Close all Python processes and try again")
                logger.error("2. Run: pip uninstall regex -y && pip install regex --no-cache-dir")
                logger.error("3. Check if antivirus is blocking the DLL")
                raise RuntimeError(f"regex DLL import failed: {e}")
            logger.error(f"Error loading HuggingFace model: {e}")
            raise RuntimeError(f"Failed to initialize HuggingFace model: {e}")
    
    def analyze_test_results(self, test_results: List[Dict], code_scan_results: Dict) -> Dict:
        """
        Analyze test results using AI to identify bugs, errors, and suggestions.
        
        Args:
            test_results: List of test result dictionaries
            code_scan_results: Results from code scanning
            
        Returns:
            Dictionary with classified findings
        """
        logger.info("Starting AI analysis of test results...")
        
        # Prepare analysis prompt
        analysis_data = {
            "test_results": test_results,
            "code_structure": {
                "framework": code_scan_results.get("framework"),
                "total_routes": code_scan_results.get("total_routes"),
                "total_pages": code_scan_results.get("total_pages")
            }
        }
        
        prompt = self._create_analysis_prompt(analysis_data)
        
        try:
            if self.client_type == "huggingface":
                analysis_text = self._call_huggingface(prompt)
            elif self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self._get_system_prompt()},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )
                analysis_text = response.choices[0].message.content
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")
            
            # Parse AI response
            analysis = self._parse_ai_response(analysis_text)
            
            # Enhance with direct findings from test results
            analysis = self._enhance_with_direct_findings(analysis, test_results)
            
            logger.info("AI analysis completed successfully")
            return analysis
            
        except Exception as e:
            logger.error(f"Error during AI analysis: {e}")
            # Return basic analysis from direct findings
            return self._enhance_with_direct_findings({}, test_results)
    
    def _call_huggingface(self, prompt: str) -> str:
        """Call HuggingFace model for inference."""
        import torch
        
        system_prompt = self._get_system_prompt()
        full_prompt = f"{system_prompt}\n\n{prompt}\n\nPlease provide your analysis in JSON format:"
        
        try:
            inputs = self.tokenizer(full_prompt, return_tensors="pt", truncation=True, max_length=2048)
            
            if hasattr(self, 'hf_model'):
                with torch.no_grad():
                    outputs = self.hf_model.generate(
                        **inputs,
                        max_new_tokens=self.max_tokens,
                        temperature=self.temperature,
                        do_sample=True,
                        pad_token_id=self.tokenizer.eos_token_id
                    )
                
                response_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
                # Extract only the generated part
                response_text = response_text[len(full_prompt):].strip()
                return response_text
            else:
                raise ValueError("HuggingFace model not initialized")
        except Exception as e:
            logger.error(f"HuggingFace inference error: {e}")
            raise
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for AI analysis."""
        return """You are an expert QA engineer and software analyst specializing in web application testing and code quality analysis.

Your task is to analyze test results and code structure to identify:
1. BUGS - Functional errors, UI rendering issues, accessibility violations, performance problems
2. ERRORS - JavaScript errors, console errors, network errors, runtime errors
3. SUGGESTIONS - Code improvements, UI/UX enhancements, security recommendations, performance optimizations, accessibility improvements

Provide your analysis in a structured JSON format with clear classifications, severity levels, and actionable recommendations."""
    
    def _create_analysis_prompt(self, data: Dict) -> str:
        """Create analysis prompt for AI."""
        prompt = f"""Analyze the following test results and code structure to identify bugs, errors, and provide suggestions.

CODE STRUCTURE:
- Framework: {data['code_structure'].get('framework', 'unknown')}
- Total Routes: {data['code_structure'].get('total_routes', 0)}
- Total Pages: {data['code_structure'].get('total_pages', 0)}

TEST RESULTS SUMMARY:
"""
        
        for i, result in enumerate(data['test_results'][:10], 1):  # Limit to first 10 for token efficiency
            prompt += f"""
Route/Page {i}:
- URL: {result.get('url', 'N/A')}
- Status: {result.get('status', 'unknown')}
- Load Time: {result.get('load_time', 'N/A')}ms
- Console Errors: {len(result.get('console_errors', []))}
- Network Errors: {len(result.get('network_errors', []))}
- Warnings: {len(result.get('warnings', []))}
- Elements Found: {result.get('elements_found', 0)}
"""
            
            if result.get('console_errors'):
                prompt += f"- Console Error Examples: {json.dumps(result['console_errors'][:3], indent=2)}\n"
            
            if result.get('warnings'):
                prompt += f"- Warnings: {json.dumps(result['warnings'][:3], indent=2)}\n"
        
        prompt += """
Please provide a comprehensive analysis in the following JSON format:
{
  "bugs": [
    {
      "title": "Bug title",
      "description": "Detailed description",
      "severity": "critical|high|medium|low",
      "category": "functional_errors|ui_rendering_issues|accessibility_violations|performance_issues",
      "affected_routes": ["route1", "route2"],
      "recommendation": "How to fix"
    }
  ],
  "errors": [
    {
      "title": "Error title",
      "description": "Error details",
      "severity": "critical|high|medium|low",
      "category": "javascript_errors|console_errors|network_errors|runtime_errors",
      "affected_routes": ["route1"],
      "recommendation": "How to resolve"
    }
  ],
  "suggestions": [
    {
      "title": "Suggestion title",
      "description": "Detailed suggestion",
      "severity": "high|medium|low|info",
      "category": "code_improvements|ui_ux_enhancements|security_recommendations|performance_optimizations|accessibility_improvements",
      "affected_routes": ["route1"],
      "recommendation": "Implementation guidance"
    }
  ],
  "summary": {
    "total_bugs": 0,
    "total_errors": 0,
    "total_suggestions": 0,
    "critical_issues": 0,
    "overall_health_score": 0-100
  }
}
"""
        
        return prompt
    
    def _parse_ai_response(self, response_text: str) -> Dict:
        """Parse AI response into structured format."""
        try:
            # Try to extract JSON from response
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            
            if json_start is not None and json_end is not None and json_start >= 0 and json_end > json_start:
                json_str = response_text[json_start:json_end]
                return json.loads(json_str)
            else:
                logger.warning("Could not find JSON in AI response")
                return {}
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing AI response JSON: {e}")
            return {}
    
    def _enhance_with_direct_findings(self, analysis: Dict, test_results: List[Dict]) -> Dict:
        """Enhance AI analysis with direct findings from test results."""
        if "bugs" not in analysis:
            analysis["bugs"] = []
        if "errors" not in analysis:
            analysis["errors"] = []
        if "suggestions" not in analysis:
            analysis["suggestions"] = []
        
        # Extract direct findings
        for result in test_results:
            url = result.get("url", "unknown")
            
            # Add console errors
            for console_error in result.get("console_errors", []):
                analysis["errors"].append({
                    "title": "Console Error",
                    "description": console_error.get("text", "Unknown console error"),
                    "severity": "high",
                    "category": "console_errors",
                    "affected_routes": [url],
                    "recommendation": "Check browser console and fix JavaScript errors"
                })
            
            # Add network errors
            for network_error in result.get("network_errors", []):
                analysis["errors"].append({
                    "title": "Network Request Failed",
                    "description": f"Failed to load: {network_error.get('url', 'unknown')}",
                    "severity": "medium",
                    "category": "network_errors",
                    "affected_routes": [url],
                    "recommendation": "Check network requests and ensure all resources are available"
                })
            
            # Add warnings as bugs or suggestions
            for warning in result.get("warnings", []):
                if warning.get("category") == "accessibility_violations":
                    analysis["bugs"].append({
                        "title": warning.get("message", "Accessibility Issue"),
                        "description": warning.get("message", ""),
                        "severity": warning.get("severity", "medium"),
                        "category": "accessibility_violations",
                        "affected_routes": [url],
                        "recommendation": "Fix accessibility violations to ensure WCAG compliance"
                    })
            
            # Performance suggestions
            load_time = result.get("load_time")
            if load_time is not None and load_time > 3000:
                analysis["suggestions"].append({
                    "title": "Slow Page Load Time",
                    "description": f"Page load time is {load_time:.0f}ms, which is above recommended threshold",
                    "severity": "medium",
                    "category": "performance_optimizations",
                    "affected_routes": [url],
                    "recommendation": "Optimize page load time through code splitting, lazy loading, and resource optimization"
                })
        
        # Calculate summary
        analysis["summary"] = {
            "total_bugs": len(analysis["bugs"]),
            "total_errors": len(analysis["errors"]),
            "total_suggestions": len(analysis["suggestions"]),
            "critical_issues": len([b for b in analysis["bugs"] if b.get("severity") == "critical"]) + 
                             len([e for e in analysis["errors"] if e.get("severity") == "critical"]),
            "overall_health_score": self._calculate_health_score(analysis)
        }
        
        return analysis
    
    def _calculate_health_score(self, analysis: Dict) -> int:
        """Calculate overall health score (0-100)."""
        bugs = analysis.get("bugs", [])
        errors = analysis.get("errors", [])
        
        critical = len([b for b in bugs if b.get("severity") == "critical"]) + \
                  len([e for e in errors if e.get("severity") == "critical"])
        high = len([b for b in bugs if b.get("severity") == "high"]) + \
               len([e for e in errors if e.get("severity") == "high"])
        medium = len([b for b in bugs if b.get("severity") == "medium"]) + \
                 len([e for e in errors if e.get("severity") == "medium"])
        low = len([b for b in bugs if b.get("severity") == "low"]) + \
              len([e for e in errors if e.get("severity") == "low"])
        
        # Calculate score (100 - penalties)
        score = 100
        score -= critical * 20
        score -= high * 10
        score -= medium * 5
        score -= low * 2
        
        return max(0, min(100, score))


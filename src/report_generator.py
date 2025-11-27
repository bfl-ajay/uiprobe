"""Report generator for creating industry-standard test reports."""
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List
from jinja2 import Template
from src.utils.logger import setup_logger
from src.utils.config_loader import ConfigLoader

logger = setup_logger()


class ReportGenerator:
    """Generate industry-standard test reports."""
    
    def __init__(self, config: ConfigLoader):
        self.config = config
        self.output_dir = Path(config.get("reports.output_directory", "./reports"))
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.formats = config.get("reports.format", ["html", "json"])
        self.include_screenshots = config.get("reports.include_screenshots", True)
        self.severity_levels = config.get("reports.severity_levels", 
                                          ["critical", "high", "medium", "low", "info"])
    
    def generate_report(self, analysis_results: Dict, test_results: List[Dict], 
                       code_scan_results: Dict, repo_info: Dict) -> Dict[str, str]:
        """
        Generate comprehensive test report.
        
        Args:
            analysis_results: AI analysis results
            test_results: Test execution results
            code_scan_results: Code scanning results
            repo_info: Repository information
            
        Returns:
            Dictionary with paths to generated reports
        """
        logger.info("Generating test reports...")
        
        # Create timestamp for report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_name = f"test_report_{timestamp}"
        
        report_paths = {}
        
        # Prepare report data
        report_data = {
            "timestamp": datetime.now().isoformat(),
            "report_name": report_name,
            "repository": repo_info,
            "code_scan": code_scan_results,
            "test_summary": {
                "total_routes_tested": len(test_results),
                "successful_tests": len([r for r in test_results if r.get("status") == "success"]),
                "failed_tests": len([r for r in test_results if r.get("status") == "failed"]),
                "error_tests": len([r for r in test_results if r.get("status") == "error"])
            },
            "analysis": analysis_results,
            "test_results": test_results
        }
        
        # Generate reports in requested formats
        if "json" in self.formats:
            json_path = self._generate_json_report(report_data, report_name)
            report_paths["json"] = json_path
        
        if "html" in self.formats:
            html_path = self._generate_html_report(report_data, report_name)
            report_paths["html"] = html_path
        
        if "pdf" in self.formats:
            pdf_path = self._generate_pdf_report(report_data, report_name)
            report_paths["pdf"] = pdf_path
        
        logger.info(f"Reports generated successfully: {list(report_paths.keys())}")
        return report_paths
    
    def _generate_json_report(self, data: Dict, report_name: str) -> str:
        """Generate JSON report."""
        json_path = self.output_dir / f"{report_name}.json"
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"JSON report generated: {json_path}")
        return str(json_path)
    
    def _generate_html_report(self, data: Dict, report_name: str) -> str:
        """Generate HTML report."""
        html_path = self.output_dir / f"{report_name}.html"
        
        template = self._get_html_template()
        html_content = template.render(**data)
        
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"HTML report generated: {html_path}")
        return str(html_path)
    
    def _generate_pdf_report(self, data: Dict, report_name: str) -> str:
        """Generate PDF report."""
        try:
            from weasyprint import HTML
            
            # First generate HTML
            html_path = self.output_dir / f"{report_name}_temp.html"
            template = self._get_html_template()
            html_content = template.render(**data)
            
            with open(html_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            # Convert to PDF
            pdf_path = self.output_dir / f"{report_name}.pdf"
            HTML(filename=str(html_path)).write_pdf(str(pdf_path))
            
            # Clean up temp HTML
            html_path.unlink()
            
            logger.info(f"PDF report generated: {pdf_path}")
            return str(pdf_path)
        except ImportError:
            logger.warning("WeasyPrint not available, skipping PDF generation")
            return ""
        except Exception as e:
            logger.error(f"Error generating PDF: {e}")
            return ""
    
    def _get_html_template(self) -> Template:
        """Get HTML report template."""
        template_str = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI UI Testing Report - {{ report_name }}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
            margin-bottom: 30px;
        }
        h2 {
            color: #34495e;
            margin-top: 30px;
            margin-bottom: 15px;
            border-left: 4px solid #3498db;
            padding-left: 10px;
        }
        h3 {
            color: #555;
            margin-top: 20px;
            margin-bottom: 10px;
        }
        .summary {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        .summary-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }
        .summary-card h3 {
            color: white;
            font-size: 2em;
            margin: 0;
        }
        .summary-card p {
            margin-top: 5px;
            opacity: 0.9;
        }
        .health-score {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }
        .severity-critical { border-left: 4px solid #e74c3c; background: #fee; }
        .severity-high { border-left: 4px solid #e67e22; background: #ffe8e0; }
        .severity-medium { border-left: 4px solid #f39c12; background: #fff8e0; }
        .severity-low { border-left: 4px solid #3498db; background: #e0f4ff; }
        .severity-info { border-left: 4px solid #95a5a6; background: #f5f5f5; }
        .issue-card {
            padding: 15px;
            margin: 10px 0;
            border-radius: 4px;
            background: white;
        }
        .issue-title {
            font-weight: bold;
            font-size: 1.1em;
            margin-bottom: 8px;
        }
        .issue-description {
            margin: 8px 0;
            color: #666;
        }
        .issue-meta {
            font-size: 0.9em;
            color: #888;
            margin-top: 8px;
        }
        .route-list {
            list-style: none;
            padding-left: 0;
        }
        .route-list li {
            padding: 5px 0;
            border-bottom: 1px solid #eee;
        }
        .test-result {
            padding: 15px;
            margin: 10px 0;
            border-radius: 4px;
            background: #f9f9f9;
        }
        .status-success { border-left: 4px solid #27ae60; }
        .status-failed { border-left: 4px solid #e74c3c; }
        .status-error { border-left: 4px solid #c0392b; }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background: #3498db;
            color: white;
        }
        tr:hover {
            background: #f5f5f5;
        }
        .badge {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.85em;
            font-weight: bold;
        }
        .badge-critical { background: #e74c3c; color: white; }
        .badge-high { background: #e67e22; color: white; }
        .badge-medium { background: #f39c12; color: white; }
        .badge-low { background: #3498db; color: white; }
        .badge-info { background: #95a5a6; color: white; }
        .footer {
            margin-top: 40px;
            padding-top: 20px;
            border-top: 2px solid #eee;
            text-align: center;
            color: #888;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 AI-Powered UI Testing Report</h1>
        
        <div class="summary">
            <div class="summary-card">
                <h3>{{ analysis.summary.total_bugs }}</h3>
                <p>Bugs Found</p>
            </div>
            <div class="summary-card">
                <h3>{{ analysis.summary.total_errors }}</h3>
                <p>Errors Detected</p>
            </div>
            <div class="summary-card">
                <h3>{{ analysis.summary.total_suggestions }}</h3>
                <p>Suggestions</p>
            </div>
            <div class="summary-card health-score">
                <h3>{{ analysis.summary.overall_health_score }}</h3>
                <p>Health Score</p>
            </div>
        </div>
        
        <h2>Repository Information</h2>
        <table>
            <tr><th>Property</th><th>Value</th></tr>
            <tr><td>Repository URL</td><td>{{ repository.url }}</td></tr>
            <tr><td>Branch</td><td>{{ repository.branch }}</td></tr>
            <tr><td>Commit</td><td>{{ repository.commit[:8] }}</td></tr>
            <tr><td>Author</td><td>{{ repository.author }}</td></tr>
            <tr><td>Framework</td><td>{{ code_scan.framework }}</td></tr>
            <tr><td>Total Routes</td><td>{{ code_scan.total_routes }}</td></tr>
            <tr><td>Total Pages</td><td>{{ code_scan.total_pages }}</td></tr>
        </table>
        
        <h2>Test Summary</h2>
        <table>
            <tr><th>Metric</th><th>Count</th></tr>
            <tr><td>Total Routes Tested</td><td>{{ test_summary.total_routes_tested }}</td></tr>
            <tr><td>Successful Tests</td><td>{{ test_summary.successful_tests }}</td></tr>
            <tr><td>Failed Tests</td><td>{{ test_summary.failed_tests }}</td></tr>
            <tr><td>Error Tests</td><td>{{ test_summary.error_tests }}</td></tr>
        </table>
        
        {% if analysis.bugs %}
        <h2>🐛 Bugs</h2>
        {% for bug in analysis.bugs %}
        <div class="issue-card severity-{{ bug.severity }}">
            <div class="issue-title">
                <span class="badge badge-{{ bug.severity }}">{{ bug.severity.upper() }}</span>
                {{ bug.title }}
            </div>
            <div class="issue-description">{{ bug.description }}</div>
            <div class="issue-meta">
                <strong>Category:</strong> {{ bug.category }}<br>
                <strong>Affected Routes:</strong> {{ bug.affected_routes|join(', ') }}<br>
                <strong>Recommendation:</strong> {{ bug.recommendation }}
            </div>
        </div>
        {% endfor %}
        {% endif %}
        
        {% if analysis.errors %}
        <h2>❌ Errors</h2>
        {% for error in analysis.errors %}
        <div class="issue-card severity-{{ error.severity }}">
            <div class="issue-title">
                <span class="badge badge-{{ error.severity }}">{{ error.severity.upper() }}</span>
                {{ error.title }}
            </div>
            <div class="issue-description">{{ error.description }}</div>
            <div class="issue-meta">
                <strong>Category:</strong> {{ error.category }}<br>
                <strong>Affected Routes:</strong> {{ error.affected_routes|join(', ') }}<br>
                <strong>Recommendation:</strong> {{ error.recommendation }}
            </div>
        </div>
        {% endfor %}
        {% endif %}
        
        {% if analysis.suggestions %}
        <h2>💡 Suggestions</h2>
        {% for suggestion in analysis.suggestions %}
        <div class="issue-card severity-{{ suggestion.severity }}">
            <div class="issue-title">
                <span class="badge badge-{{ suggestion.severity }}">{{ suggestion.severity.upper() }}</span>
                {{ suggestion.title }}
            </div>
            <div class="issue-description">{{ suggestion.description }}</div>
            <div class="issue-meta">
                <strong>Category:</strong> {{ suggestion.category }}<br>
                <strong>Affected Routes:</strong> {{ suggestion.affected_routes|join(', ') }}<br>
                <strong>Recommendation:</strong> {{ suggestion.recommendation }}
            </div>
        </div>
        {% endfor %}
        {% endif %}
        
        <h2>Test Results by Route</h2>
        {% for result in test_results %}
        <div class="test-result status-{{ result.status }}">
            <h3>{{ result.url }}</h3>
            <table>
                <tr><td>Status</td><td><strong>{{ result.status }}</strong></td></tr>
                <tr><td>Load Time</td><td>{{ result.load_time }}ms</td></tr>
                <tr><td>Elements Found</td><td>{{ result.elements_found }}</td></tr>
                <tr><td>Console Errors</td><td>{{ result.console_errors|length }}</td></tr>
                <tr><td>Network Errors</td><td>{{ result.network_errors|length }}</td></tr>
                <tr><td>Warnings</td><td>{{ result.warnings|length }}</td></tr>
            </table>
        </div>
        {% endfor %}
        
        <div class="footer">
            <p>Report generated on {{ timestamp }} by AI UI Testing Automation System</p>
        </div>
    </div>
</body>
</html>"""
        
        return Template(template_str)


# 📁 Project Structure

This document describes the architecture and components of the AI UI Testing Automation System.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Main Entry Point                         │
│                      (main.py)                              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                  Automation Orchestrator                     │
│                  (src/orchestrator.py)                       │
│  Coordinates all components in the automation pipeline       │
└──────┬──────────┬──────────┬──────────┬──────────┬──────────┘
       │          │          │          │          │
       ▼          ▼          ▼          ▼          ▼
┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
│   Git    │ │   Code   │ │    UI    │ │    AI    │ │  Report  │
│ Handler  │ │ Scanner  │ │  Tester  │ │ Analyzer │ │ Generator│
└──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘
```

## Component Details

### 1. Git Handler (`src/git_handler.py`)
**Purpose**: Clone and manage Git repositories

**Key Functions**:
- `clone_repository()` - Clone repository from URL
- `get_repository_info()` - Extract repository metadata
- `cleanup()` - Remove cloned repositories

**Dependencies**: GitPython

### 2. Code Scanner (`src/code_scanner.py`)
**Purpose**: Discover routes, pages, and components from codebase

**Key Functions**:
- `scan_repository()` - Main scanning function
- `_detect_framework()` - Auto-detect web framework
- Framework-specific scanners (Django, Flask, FastAPI, React, Vue, Angular)

**Supported Frameworks**:
- Backend: Django, Flask, FastAPI
- Frontend: React, Vue, Angular
- Generic: HTML-based projects

### 3. UI Tester (`src/ui_tester.py`)
**Purpose**: Automated UI testing using Playwright

**Key Functions**:
- `test_page()` - Test a single page/route
- `test_routes()` - Test multiple routes
- `_check_common_issues()` - Detect accessibility and UI issues

**Features**:
- Console error capture
- Network error monitoring
- Performance metrics
- Screenshot capture
- Accessibility checks

### 4. AI Analyzer (`src/ai_analyzer.py`)
**Purpose**: AI-powered analysis of test results

**Key Functions**:
- `analyze_test_results()` - Main analysis function
- `_create_analysis_prompt()` - Generate AI prompts
- `_parse_ai_response()` - Parse AI output
- `_enhance_with_direct_findings()` - Combine AI and direct findings

**AI Providers**:
- OpenAI (GPT-4)
- Anthropic (Claude)

**Output Categories**:
- Bugs (functional, UI, accessibility, performance)
- Errors (JavaScript, console, network, runtime)
- Suggestions (code, UI/UX, security, performance, accessibility)

### 5. Report Generator (`src/report_generator.py`)
**Purpose**: Generate industry-standard reports

**Key Functions**:
- `generate_report()` - Main report generation
- `_generate_html_report()` - HTML format
- `_generate_json_report()` - JSON format
- `_generate_pdf_report()` - PDF format

**Report Formats**:
- HTML: Interactive, visual reports
- JSON: Machine-readable format
- PDF: Printable reports

### 6. Orchestrator (`src/orchestrator.py`)
**Purpose**: Coordinate all components

**Key Functions**:
- `run_full_automation()` - Complete automation pipeline
- `run()` - Synchronous wrapper

**Pipeline Steps**:
1. Clone repository
2. Scan codebase
3. Test UI
4. AI analysis
5. Generate reports

## Utility Modules

### Config Loader (`src/utils/config_loader.py`)
- Loads configuration from YAML
- Supports dot notation for nested config
- Provides defaults if config missing

### Logger (`src/utils/logger.py`)
- Colored console output
- File logging
- Multiple log levels

## Data Flow

```
1. User Input (repo URL, base URL)
   ↓
2. Git Handler → Clone Repository
   ↓
3. Code Scanner → Discover Routes/Pages
   ↓
4. UI Tester → Test Each Route
   ↓
5. AI Analyzer → Analyze Results
   ↓
6. Report Generator → Create Reports
   ↓
7. Output (HTML/JSON/PDF Reports)
```

## Configuration

Configuration is managed through `config.yaml`:

- **Git Settings**: Clone directory, timeout
- **AI Settings**: Provider, model, temperature
- **Testing Settings**: Browser, headless mode, timeout
- **Report Settings**: Output directory, formats
- **Classification**: Categories for bugs, errors, suggestions

## Error Handling

Each component includes:
- Try-catch blocks for error handling
- Logging for debugging
- Graceful degradation (e.g., fallback analysis if AI fails)

## Extensibility

The system is designed to be extensible:

1. **New Frameworks**: Add scanner methods in `code_scanner.py`
2. **New Test Types**: Extend `ui_tester.py` with new test functions
3. **New AI Providers**: Add provider support in `ai_analyzer.py`
4. **New Report Formats**: Add generators in `report_generator.py`

## Performance Considerations

- Shallow Git clones (depth=1) for faster cloning
- Parallel testing capability (can be extended)
- Configurable timeouts
- Efficient code scanning with pattern matching

## Security

- API keys stored in `.env` (gitignored)
- No hardcoded credentials
- Safe file operations
- Repository cleanup options

---

**Last Updated**: 2024


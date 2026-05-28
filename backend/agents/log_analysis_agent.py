"""
Log Analysis Agent: Parses CI/CD logs and extracts structured errors.
"""
import re
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class LogAnalysisAgent:
    """Analyzes CI/CD logs to extract structured error information."""
    
    # Regex patterns for common errors
    ERROR_PATTERNS = {
        'missing_dependency': [
            r"ModuleNotFoundError: No module named ['\"]([\w\-\.]+)['\"]",
            r"ImportError: cannot import name ['\"]?(\w+)['\"]?",
            r"package ['\"]?([\w\-\.]+)['\"]? is not installed",
            r"Could not find a version that satisfies the requirement ([\w\-\.]+)",
        ],
        'syntax_error': [
            r"SyntaxError: (.+)",
            r"IndentationError: (.+)",
        ],
        'test_failure': [
            r"FAILED\s+(.+)",
            r"AssertionError: (.+)",
            r"test.*failed",
        ],
        'build_error': [
            r"ERROR: (.+)",
            r"Build failed",
            r"npm ERR! (.+)",
        ],
        'permission_error': [
            r"PermissionError: (.+)",
            r"EACCES: (.+)",
        ],
        'timeout_error': [
            r"TimeoutError: (.+)",
            r"timed out",
        ],
    }
    
    def __init__(self, db):
        """Initialize log analysis agent."""
        self.db = db
    
    async def process(self, run_id: str, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process logs and extract structured errors."""
        start_time = datetime.now()
        
        try:
            # Fetch logs from GitHub
            logs_url = event_data.get('logs_url')
            if not logs_url:
                return {'error': 'No logs URL provided'}
            
            raw_logs = await self._fetch_logs(logs_url)
            if not raw_logs:
                return {'error': 'Failed to fetch logs'}
            
            # Parse logs
            parsed_errors = self._parse_logs(raw_logs)
            
            result = {
                'raw_logs': raw_logs[:5000],  # Store first 5KB
                'errors': parsed_errors,
                'error_count': len(parsed_errors),
                'primary_error': parsed_errors[0] if parsed_errors else None
            }
            
            self.db.add_agent_log(
                run_id=run_id,
                agent_name='log_analysis',
                state='LOG_PARSED',
                input_data={'logs_url': logs_url, 'log_length': len(raw_logs)},
                output_data=result,
                execution_time_ms=int((datetime.now() - start_time).total_seconds() * 1000)
            )
            
            return result
        
        except Exception as e:
            logger.error(f"Log analysis agent error: {e}", exc_info=True)
            self.db.add_agent_log(
                run_id=run_id,
                agent_name='log_analysis',
                state='LOG_PARSED',
                error_message=str(e)
            )
            return {'error': str(e)}
    
    async def _fetch_logs(self, logs_url: str) -> Optional[str]:
        """Fetch logs from GitHub API."""
        try:
            # In production, this would use authenticated GitHub API client
            # For now, return a placeholder that simulates log fetching
            # You would replace this with actual GitHub API call
            
            # Example: response = requests.get(logs_url, headers={'Authorization': f'token {token}'})
            # For demo purposes, we'll simulate common error patterns
            
            return self._simulate_logs()
        
        except Exception as e:
            logger.error(f"Error fetching logs: {e}")
            return None
    
    def _simulate_logs(self) -> str:
        """Simulate CI logs for demo purposes."""
        return """
Running tests...
Collecting dependencies...
ERROR: Could not find a version that satisfies the requirement requests==2.99.0
ModuleNotFoundError: No module named 'pytest'
FAILED tests/test_example.py::test_basic - AssertionError: Expected 5, got 3
Build failed with exit code 1
"""
    
    def _parse_logs(self, logs: str) -> List[Dict[str, Any]]:
        """Parse logs using regex patterns."""
        errors = []
        lines = logs.split('\n')
        
        for error_type, patterns in self.ERROR_PATTERNS.items():
            for pattern in patterns:
                for line_num, line in enumerate(lines, 1):
                    match = re.search(pattern, line, re.IGNORECASE)
                    if match:
                        errors.append({
                            'type': error_type,
                            'message': match.group(0),
                            'details': match.group(1) if match.groups() else None,
                            'line_number': line_num,
                            'line_content': line.strip()
                        })
                        break  # Only capture first occurrence per pattern
        
        # Sort by line number
        errors.sort(key=lambda x: x['line_number'])
        
        # If no patterns matched, use fallback LLM-style analysis
        if not errors:
            errors.append({
                'type': 'unknown',
                'message': 'Unknown error pattern detected',
                'details': logs[:200],  # First 200 chars
                'line_number': 0,
                'line_content': ''
            })
        
        return errors


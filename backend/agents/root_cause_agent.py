"""
Root Cause Agent: Maps errors to predefined fix strategies.
"""
import logging
from typing import Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class RootCauseAgent:
    """Identifies root cause and maps to fix strategy."""
    
    # Error type to fix strategy mapping
    ERROR_TO_STRATEGY = {
        'missing_dependency': {
            'strategy': 'add_dependency',
            'confidence': 0.9,
            'file_patterns': ['requirements.txt', 'package.json', 'Pipfile', 'pyproject.toml']
        },
        'syntax_error': {
            'strategy': 'fix_syntax',
            'confidence': 0.8,
            'file_patterns': ['*.py', '*.js', '*.ts']
        },
        'test_failure': {
            'strategy': 'fix_test',
            'confidence': 0.7,
            'file_patterns': ['test_*.py', '*_test.py', '*.test.js']
        },
        'build_error': {
            'strategy': 'fix_build',
            'confidence': 0.75,
            'file_patterns': ['Dockerfile', '*.yml', '*.yaml']
        },
        'permission_error': {
            'strategy': 'fix_permissions',
            'confidence': 0.85,
            'file_patterns': []
        },
        'timeout_error': {
            'strategy': 'increase_timeout',
            'confidence': 0.8,
            'file_patterns': ['*.yml', '*.yaml']
        },
        'unknown': {
            'strategy': 'generic_fix',
            'confidence': 0.5,
            'file_patterns': []
        }
    }
    
    def __init__(self, db):
        """Initialize root cause agent."""
        self.db = db
    
    async def process(self, run_id: str, log_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process log analysis and identify root cause."""
        start_time = datetime.now()
        
        try:
            errors = log_data.get('errors', [])
            if not errors:
                return {'error': 'No errors found in logs'}
            
            primary_error = errors[0]
            error_type = primary_error.get('type', 'unknown')
            
            # Map error to strategy
            strategy_info = self.ERROR_TO_STRATEGY.get(error_type, self.ERROR_TO_STRATEGY['unknown'])
            
            root_cause = {
                'error_type': error_type,
                'error_message': primary_error.get('message'),
                'error_details': primary_error.get('details'),
                'strategy': strategy_info['strategy'],
                'confidence': strategy_info['confidence'],
                'file_patterns': strategy_info['file_patterns'],
                'all_errors': errors,
                'context': {
                    'line_number': primary_error.get('line_number'),
                    'line_content': primary_error.get('line_content')
                }
            }
            
            self.db.add_agent_log(
                run_id=run_id,
                agent_name='root_cause',
                state='ROOT_CAUSE_IDENTIFIED',
                input_data={'error_count': len(errors), 'primary_error_type': error_type},
                output_data=root_cause,
                execution_time_ms=int((datetime.now() - start_time).total_seconds() * 1000)
            )
            
            return root_cause
        
        except Exception as e:
            logger.error(f"Root cause agent error: {e}", exc_info=True)
            self.db.add_agent_log(
                run_id=run_id,
                agent_name='root_cause',
                state='ROOT_CAUSE_IDENTIFIED',
                error_message=str(e)
            )
            return {'error': str(e)}


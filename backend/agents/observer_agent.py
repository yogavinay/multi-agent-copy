"""
Observer Agent: Normalizes GitHub webhook events.
"""
import logging
from typing import Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class ObserverAgent:
    """Observes and normalizes GitHub webhook events."""
    
    def __init__(self, db):
        """Initialize observer agent."""
        self.db = db
    
    async def process(self, event_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Process and normalize GitHub webhook event."""
        start_time = datetime.now()
        
        try:
            normalized = self._normalize_event(event_type, payload)
            
            if normalized and normalized.get('should_process'):
                self.db.add_agent_log(
                    run_id=normalized['run_id'],
                    agent_name='observer',
                    state='RECEIVED',
                    input_data={'event_type': event_type, 'payload_keys': list(payload.keys())},
                    output_data=normalized,
                    execution_time_ms=int((datetime.now() - start_time).total_seconds() * 1000)
                )
            
            return normalized
        
        except Exception as e:
            logger.error(f"Observer agent error: {e}", exc_info=True)
            return {'error': str(e), 'should_process': False}
    
    def _normalize_event(self, event_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize different GitHub event types to common format."""
        
        # Handle workflow_run events
        if event_type == 'workflow_run':
            workflow_run = payload.get('workflow_run', {})
            conclusion = workflow_run.get('conclusion')
            
            # Only process failed workflows
            if conclusion not in ['failure', 'cancelled']:
                return {'should_process': False, 'reason': f'Workflow not failed: {conclusion}'}
            
            repository = payload.get('repository', {})
            
            return {
                'should_process': True,
                'run_id': str(workflow_run.get('id')),
                'repository': repository.get('full_name', ''),
                'workflow_name': workflow_run.get('name', ''),
                'workflow_id': workflow_run.get('workflow_id'),
                'branch': workflow_run.get('head_branch', ''),
                'commit_sha': workflow_run.get('head_sha', ''),
                'conclusion': conclusion,
                'run_url': workflow_run.get('html_url', ''),
                'logs_url': workflow_run.get('logs_url', ''),
                'event_type': event_type
            }
        
        # Handle check_run events
        elif event_type == 'check_run':
            check_run = payload.get('check_run', {})
            conclusion = check_run.get('conclusion')
            
            if conclusion not in ['failure', 'cancelled']:
                return {'should_process': False, 'reason': f'Check run not failed: {conclusion}'}
            
            repository = payload.get('repository', {})
            
            return {
                'should_process': True,
                'run_id': str(check_run.get('id')),
                'repository': repository.get('full_name', ''),
                'workflow_name': check_run.get('name', ''),
                'branch': check_run.get('head_branch', ''),
                'commit_sha': check_run.get('head_sha', ''),
                'conclusion': conclusion,
                'run_url': check_run.get('html_url', ''),
                'event_type': event_type
            }
        
        else:
            return {'should_process': False, 'reason': f'Unsupported event type: {event_type}'}


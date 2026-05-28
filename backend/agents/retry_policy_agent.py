"""
Retry Policy Agent: Decides whether to retry pipeline and executes retry.
"""
import logging
from typing import Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class RetryPolicyAgent:
    """Manages retry logic for failed pipelines."""
    
    # Retry configuration
    MAX_RETRIES = 3
    CONFIDENCE_THRESHOLD = 0.7
    RETRY_DELAY_SECONDS = 30
    
    def __init__(self, db, github_client):
        """Initialize retry policy agent."""
        self.db = db
        self.github_client = github_client
    
    async def process(self, run_id: str, pr_result: Dict[str, Any],
                     event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Decide and execute pipeline retry."""
        start_time = datetime.now()
        
        try:
            # Get current run info
            run = self.db.get_pipeline_run(run_id)
            if not run:
                return {'error': 'Run not found', 'retried': False}
            
            retry_count = run.get('retry_count', 0)
            confidence = run.get('confidence_score', 0.0)
            
            # Check retry conditions
            should_retry = self._should_retry(retry_count, confidence, pr_result)
            
            if not should_retry:
                result = {
                    'retried': False,
                    'reason': self._get_skip_reason(retry_count, confidence),
                    'retry_count': retry_count
                }
                
                self.db.add_agent_log(
                    run_id=run_id,
                    agent_name='retry_policy',
                    state='PIPELINE_RETRIED',
                    input_data={'retry_count': retry_count, 'confidence': confidence},
                    output_data=result,
                    execution_time_ms=int((datetime.now() - start_time).total_seconds() * 1000)
                )
                
                return result
            
            # Execute retry
            retry_result = await self._execute_retry(run_id, pr_result, event_data)
            
            if retry_result.get('success'):
                self.db.increment_retry_count(run_id)
            
            result = {
                'retried': retry_result.get('success', False),
                'retry_count': retry_count + 1,
                'workflow_run_id': retry_result.get('workflow_run_id'),
                'reason': 'Retry executed successfully' if retry_result.get('success') else retry_result.get('error')
            }
            
            self.db.add_agent_log(
                run_id=run_id,
                agent_name='retry_policy',
                state='PIPELINE_RETRIED',
                input_data={'retry_count': retry_count, 'confidence': confidence},
                output_data=result,
                execution_time_ms=int((datetime.now() - start_time).total_seconds() * 1000)
            )
            
            return result
        
        except Exception as e:
            logger.error(f"Retry policy agent error: {e}", exc_info=True)
            self.db.add_agent_log(
                run_id=run_id,
                agent_name='retry_policy',
                state='PIPELINE_RETRIED',
                error_message=str(e)
            )
            return {'error': str(e), 'retried': False}
    
    def _should_retry(self, retry_count: int, confidence: float,
                     pr_result: Dict[str, Any]) -> bool:
        """Determine if pipeline should be retried."""
        # Don't retry if max retries reached
        if retry_count >= self.MAX_RETRIES:
            return False
        
        # Don't retry if confidence is too low
        if confidence < self.CONFIDENCE_THRESHOLD:
            return False
        
        # Don't retry if PR creation failed
        if not pr_result.get('pr_number'):
            return False
        
        return True
    
    def _get_skip_reason(self, retry_count: int, confidence: float) -> str:
        """Get reason for skipping retry."""
        if retry_count >= self.MAX_RETRIES:
            return f"Maximum retries ({self.MAX_RETRIES}) reached"
        elif confidence < self.CONFIDENCE_THRESHOLD:
            return f"Confidence ({confidence:.0%}) below threshold ({self.CONFIDENCE_THRESHOLD:.0%})"
        else:
            return "Unknown reason"
    
    async def _execute_retry(self, run_id: str, pr_result: Dict[str, Any],
                            event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute pipeline retry via GitHub API."""
        try:
            repository = event_data.get('repository', '')
            workflow_name = event_data.get('workflow_name', '')
            branch_name = pr_result.get('branch_name', '')
            
            # Trigger workflow rerun on the new branch
            result = await self.github_client.trigger_workflow(
                repository, workflow_name, branch_name
            )
            
            return result
        
        except Exception as e:
            logger.error(f"Error executing retry: {e}")
            return {'success': False, 'error': str(e)}


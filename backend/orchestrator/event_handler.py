"""
Event handler for processing GitHub webhooks and orchestrating agents.
"""
import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime
import uuid

from orchestrator.state_machine import StateMachine, PipelineState
from agents.observer_agent import ObserverAgent
from agents.log_analysis_agent import LogAnalysisAgent
from agents.root_cause_agent import RootCauseAgent
from agents.fix_generator_agent import FixGeneratorAgent
from agents.test_validator_agent import TestValidatorAgent
from agents.pr_manager_agent import PRManagerAgent
from agents.retry_policy_agent import RetryPolicyAgent

logger = logging.getLogger(__name__)

class EventHandler:
    """Handles GitHub webhook events and orchestrates agent pipeline."""
    
    def __init__(self, db, github_client, state_machine: StateMachine):
        """Initialize event handler with dependencies."""
        self.db = db
        self.github_client = github_client
        self.state_machine = state_machine
        
        # Initialize agents
        self.observer = ObserverAgent(db)
        self.log_analyzer = LogAnalysisAgent(db)
        self.root_cause = RootCauseAgent(db)
        self.fix_generator = FixGeneratorAgent(db)
        self.test_validator = TestValidatorAgent(db)
        self.pr_manager = PRManagerAgent(db, github_client)
        self.retry_policy = RetryPolicyAgent(db, github_client)
    
    async def handle_webhook(self, event_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Process GitHub webhook event."""
        try:
            # Observer agent normalizes the event
            normalized = await self.observer.process(event_type, payload)
            
            if not normalized or not normalized.get('should_process'):
                return {'status': 'ignored', 'reason': normalized.get('reason', 'unknown')}
            
            run_id = normalized['run_id']
            repository = normalized['repository']
            
            # Create pipeline run record
            self.db.create_pipeline_run(
                run_id=run_id,
                repository=repository,
                workflow_name=normalized.get('workflow_name'),
                branch=normalized.get('branch'),
                commit_sha=normalized.get('commit_sha'),
                metadata=normalized
            )
            
            # Transition to RECEIVED state
            self.state_machine.transition(run_id, PipelineState.RECEIVED, normalized)
            
            # Process pipeline asynchronously
            asyncio.create_task(self._process_pipeline(run_id, normalized))
            
            return {
                'status': 'accepted',
                'run_id': run_id,
                'repository': repository
            }
        
        except Exception as e:
            logger.error(f"Error handling webhook: {e}", exc_info=True)
            return {'status': 'error', 'error': str(e)}
    
    async def _process_pipeline(self, run_id: str, initial_data: Dict[str, Any]):
        """Process pipeline through all states."""
        try:
            # Step 1: Parse logs
            if not self.state_machine.transition(run_id, PipelineState.LOG_PARSED):
                return
            
            log_data = await self.log_analyzer.process(run_id, initial_data)
            
            if not log_data or log_data.get('error'):
                self.state_machine.transition(
                    run_id, PipelineState.FAILED,
                    error=log_data.get('error', 'Failed to parse logs')
                )
                return
            
            # Step 2: Identify root cause
            if not self.state_machine.transition(run_id, PipelineState.ROOT_CAUSE_IDENTIFIED):
                return
            
            root_cause = await self.root_cause.process(run_id, log_data)
            
            if not root_cause or root_cause.get('error'):
                self.state_machine.transition(
                    run_id, PipelineState.FAILED,
                    error=root_cause.get('error', 'Failed to identify root cause')
                )
                return
            
            # Step 3: Generate fix
            if not self.state_machine.transition(run_id, PipelineState.FIX_GENERATED):
                return
            
            fix = await self.fix_generator.process(run_id, root_cause)
            
            if not fix or fix.get('error'):
                self.state_machine.transition(
                    run_id, PipelineState.FAILED,
                    error=fix.get('error', 'Failed to generate fix')
                )
                return
            
            # Step 4: Test in sandbox
            if not self.state_machine.transition(run_id, PipelineState.SANDBOX_TESTED):
                return
            
            test_result = await self.test_validator.process(run_id, fix, initial_data)
            
            if not test_result or not test_result.get('passed'):
                # If test failed, try to generate a new fix
                if test_result.get('retryable'):
                    logger.info(f"Sandbox test failed for {run_id}, attempting new fix")
                    # Could transition back to FIX_GENERATED here
                    self.state_machine.transition(run_id, PipelineState.FAILED,
                                                 error="Sandbox test failed")
                    return
                else:
                    self.state_machine.transition(run_id, PipelineState.FAILED,
                                                 error="Sandbox test failed and not retryable")
                    return
            
            # Step 5: Create PR
            if not self.state_machine.transition(run_id, PipelineState.PR_CREATED):
                return
            
            pr_result = await self.pr_manager.process(run_id, fix, test_result, initial_data)
            
            if not pr_result or pr_result.get('error'):
                self.state_machine.transition(
                    run_id, PipelineState.FAILED,
                    error=pr_result.get('error', 'Failed to create PR')
                )
                return
            
            # Step 6: Retry pipeline
            if not self.state_machine.transition(run_id, PipelineState.PIPELINE_RETRIED):
                return
            
            retry_result = await self.retry_policy.process(run_id, pr_result, initial_data)
            
            if retry_result and retry_result.get('retried'):
                # Pipeline was retried, wait for new webhook
                logger.info(f"Pipeline {run_id} retried successfully")
            else:
                # Complete the pipeline
                self.state_machine.transition(run_id, PipelineState.COMPLETED,
                                             metadata={'retry_result': retry_result})
        
        except Exception as e:
            logger.error(f"Error processing pipeline {run_id}: {e}", exc_info=True)
            self.state_machine.transition(run_id, PipelineState.FAILED,
                                         error=str(e))


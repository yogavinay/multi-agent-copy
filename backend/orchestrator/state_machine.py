"""
State machine for orchestrating CI/CD healing pipeline.
"""
from enum import Enum
from typing import Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class PipelineState(Enum):
    """Pipeline execution states."""
    RECEIVED = "RECEIVED"
    LOG_PARSED = "LOG_PARSED"
    ROOT_CAUSE_IDENTIFIED = "ROOT_CAUSE_IDENTIFIED"
    FIX_GENERATED = "FIX_GENERATED"
    SANDBOX_TESTED = "SANDBOX_TESTED"
    PR_CREATED = "PR_CREATED"
    PIPELINE_RETRIED = "PIPELINE_RETRIED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class StateMachine:
    """Orchestrates state transitions in the CI/CD healing pipeline."""
    
    # Valid state transitions
    TRANSITIONS = {
        PipelineState.RECEIVED: [PipelineState.LOG_PARSED, PipelineState.FAILED],
        PipelineState.LOG_PARSED: [PipelineState.ROOT_CAUSE_IDENTIFIED, PipelineState.FAILED],
        PipelineState.ROOT_CAUSE_IDENTIFIED: [PipelineState.FIX_GENERATED, PipelineState.FAILED],
        PipelineState.FIX_GENERATED: [PipelineState.SANDBOX_TESTED, PipelineState.FAILED],
        PipelineState.SANDBOX_TESTED: [PipelineState.PR_CREATED, PipelineState.FIX_GENERATED, PipelineState.FAILED],
        PipelineState.PR_CREATED: [PipelineState.PIPELINE_RETRIED, PipelineState.COMPLETED, PipelineState.FAILED],
        PipelineState.PIPELINE_RETRIED: [PipelineState.COMPLETED, PipelineState.FAILED, PipelineState.LOG_PARSED],
        PipelineState.COMPLETED: [],
        PipelineState.FAILED: []
    }
    
    def __init__(self, db):
        """Initialize state machine with database connection."""
        self.db = db
    
    def can_transition(self, current_state: PipelineState, next_state: PipelineState) -> bool:
        """Check if state transition is valid."""
        return next_state in self.TRANSITIONS.get(current_state, [])
    
    def transition(self, run_id: str, next_state: PipelineState, 
                  metadata: Dict[str, Any] = None, error: str = None) -> bool:
        """Transition to next state if valid."""
        run = self.db.get_pipeline_run(run_id)
        if not run:
            logger.error(f"Pipeline run {run_id} not found")
            return False
        
        current_state = PipelineState(run['current_state'])
        
        if not self.can_transition(current_state, next_state):
            logger.warning(f"Invalid transition from {current_state.value} to {next_state.value}")
            return False
        
        status = "active"
        if next_state == PipelineState.COMPLETED:
            status = "completed"
        elif next_state == PipelineState.FAILED:
            status = "failed"
        
        self.db.update_pipeline_state(
            run_id=run_id,
            state=next_state.value,
            status=status,
            metadata=metadata
        )
        
        logger.info(f"Pipeline {run_id} transitioned: {current_state.value} -> {next_state.value}")
        return True
    
    def get_current_state(self, run_id: str) -> Optional[PipelineState]:
        """Get current state of pipeline run."""
        run = self.db.get_pipeline_run(run_id)
        if run:
            return PipelineState(run['current_state'])
        return None
    
    def get_state_history(self, run_id: str) -> list:
        """Get state transition history from agent logs."""
        logs = self.db.get_agent_logs(run_id)
        states = []
        seen_states = set()
        
        for log in logs:
            state = log['state']
            if state not in seen_states:
                states.append({
                    'state': state,
                    'timestamp': log['timestamp'],
                    'agent': log['agent_name']
                })
                seen_states.add(state)
        
        return states


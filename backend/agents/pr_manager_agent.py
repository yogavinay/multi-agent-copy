"""
PR Manager Agent: Creates branches and pull requests.
"""
import logging
from typing import Dict, Any
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)

class PRManagerAgent:
    """Manages branch creation and pull request generation."""
    
    def __init__(self, db, github_client):
        """Initialize PR manager agent."""
        self.db = db
        self.github_client = github_client
    
    async def process(self, run_id: str, fix_data: Dict[str, Any],
                     test_result: Dict[str, Any], event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create branch and pull request with fix."""
        start_time = datetime.now()
        
        try:
            repository = event_data.get('repository', '')
            base_branch = event_data.get('branch', 'main')
            fix = fix_data.get('fix', {})
            
            # Generate branch name
            branch_name = f"cicd-healing/{run_id[:8]}"
            
            # Create branch
            branch_result = await self._create_branch(repository, base_branch, branch_name)
            
            if not branch_result.get('success'):
                return {'error': f"Failed to create branch: {branch_result.get('error')}"}
            
            # Apply fix
            commit_result = await self._apply_fix_and_commit(
                repository, branch_name, fix, run_id
            )
            
            if not commit_result.get('success'):
                return {'error': f"Failed to commit fix: {commit_result.get('error')}"}
            
            # Create pull request
            pr_result = await self._create_pull_request(
                repository, base_branch, branch_name, fix_data, test_result, run_id
            )
            
            if not pr_result.get('success'):
                return {'error': f"Failed to create PR: {pr_result.get('error')}"}
            
            # Save PR info
            self.db.save_pull_request(
                run_id=run_id,
                pr_number=pr_result['pr_number'],
                pr_url=pr_result['pr_url'],
                branch_name=branch_name
            )
            
            result = {
                'branch_name': branch_name,
                'pr_number': pr_result['pr_number'],
                'pr_url': pr_result['pr_url'],
                'commit_sha': commit_result.get('commit_sha'),
                'confidence': fix_data.get('confidence', 0.5)
            }
            
            self.db.add_agent_log(
                run_id=run_id,
                agent_name='pr_manager',
                state='PR_CREATED',
                input_data={'repository': repository, 'branch': branch_name},
                output_data=result,
                execution_time_ms=int((datetime.now() - start_time).total_seconds() * 1000)
            )
            
            return result
        
        except Exception as e:
            logger.error(f"PR manager agent error: {e}", exc_info=True)
            self.db.add_agent_log(
                run_id=run_id,
                agent_name='pr_manager',
                state='PR_CREATED',
                error_message=str(e)
            )
            return {'error': str(e)}
    
    async def _create_branch(self, repository: str, base_branch: str,
                           branch_name: str) -> Dict[str, Any]:
        """Create a new branch from base branch."""
        try:
            # In production, use GitHub API
            # For demo, simulate success
            result = await self.github_client.create_branch(
                repository, base_branch, branch_name
            )
            return result
        
        except Exception as e:
            logger.error(f"Error creating branch: {e}")
            return {'success': False, 'error': str(e)}
    
    async def _apply_fix_and_commit(self, repository: str, branch_name: str,
                                   fix: Dict[str, Any], run_id: str) -> Dict[str, Any]:
        """Apply fix to files and commit."""
        try:
            file_path = fix.get('file_path', '')
            diff = fix.get('diff', '')
            operation = fix.get('operation', 'patch')
            
            # Apply fix using GitHub API
            result = await self.github_client.apply_fix(
                repository, branch_name, file_path, diff, operation
            )
            
            return result
        
        except Exception as e:
            logger.error(f"Error applying fix: {e}")
            return {'success': False, 'error': str(e)}
    
    async def _create_pull_request(self, repository: str, base_branch: str,
                                  branch_name: str, fix_data: Dict[str, Any],
                                  test_result: Dict[str, Any], run_id: str) -> Dict[str, Any]:
        """Create pull request with fix description."""
        try:
            fix = fix_data.get('fix', {})
            confidence = fix_data.get('confidence', 0.5)
            strategy = fix_data.get('strategy', 'unknown')
            
            title = f"🤖 CI/CD Auto-Fix: {strategy.replace('_', ' ').title()}"
            
            body = f"""## Automated CI/CD Fix

This PR was automatically generated by the CI/CD Healing Agent to fix a pipeline failure.

### Fix Details
- **Strategy**: `{strategy}`
- **File**: `{fix.get('file_path', 'N/A')}`
- **Operation**: `{fix.get('operation', 'N/A')}`
- **Confidence Score**: {confidence:.0%}

### Test Results
- **Sandbox Test**: {'✅ Passed' if test_result.get('passed') else '❌ Failed'}
- **Run ID**: `{run_id}`

### Changes
```
{fix.get('diff', 'No diff available')}
```

### Next Steps
- [ ] Review the changes
- [ ] Verify tests pass
- [ ] Merge if approved

---
*Generated by Autonomous CI/CD Healing Agent*
"""
            
            result = await self.github_client.create_pull_request(
                repository, base_branch, branch_name, title, body
            )
            
            return result
        
        except Exception as e:
            logger.error(f"Error creating PR: {e}")
            return {'success': False, 'error': str(e)}


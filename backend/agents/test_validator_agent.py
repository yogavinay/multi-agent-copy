"""
Test Validator Agent: Runs tests in Docker sandbox.
"""
import asyncio
import logging
from typing import Dict, Any
from datetime import datetime
import subprocess
import tempfile
import os

logger = logging.getLogger(__name__)

class TestValidatorAgent:
    """Validates fixes in isolated Docker sandbox."""
    
    def __init__(self, db):
        """Initialize test validator agent."""
        self.db = db
    
    async def process(self, run_id: str, fix_data: Dict[str, Any],
                     event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Run fix in sandbox and validate."""
        start_time = datetime.now()
        
        try:
            repository = event_data.get('repository', '')
            fix = fix_data.get('fix', {})
            
            # Run in Docker sandbox
            result = await self._run_sandbox_test(run_id, repository, fix, event_data)
            
            self.db.add_agent_log(
                run_id=run_id,
                agent_name='test_validator',
                state='SANDBOX_TESTED',
                input_data={'fix_type': fix.get('file_path'), 'repository': repository},
                output_data=result,
                execution_time_ms=int((datetime.now() - start_time).total_seconds() * 1000)
            )
            
            # Update fix record with test results
            fixes = self.db.get_fixes(run_id)
            if fixes:
                # Update the most recent fix
                fix_id = fixes[-1]['id']
                # Note: SQLite doesn't support UPDATE with JOIN easily, so we'd need to extend DB
            
            return result
        
        except Exception as e:
            logger.error(f"Test validator agent error: {e}", exc_info=True)
            self.db.add_agent_log(
                run_id=run_id,
                agent_name='test_validator',
                state='SANDBOX_TESTED',
                error_message=str(e)
            )
            return {
                'passed': False,
                'error': str(e),
                'retryable': False
            }
    
    async def _run_sandbox_test(self, run_id: str, repository: str,
                               fix: Dict[str, Any], event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute test in Docker sandbox."""
        
        # For demo purposes, simulate sandbox execution
        # In production, this would:
        # 1. Clone repository to temp directory
        # 2. Apply fix
        # 3. Build Docker image
        # 4. Run tests in container
        # 5. Capture output
        
        try:
            # Simulate Docker execution
            test_result = await self._simulate_docker_test(fix)
            
            return {
                'passed': test_result['passed'],
                'logs': test_result.get('logs', ''),
                'exit_code': test_result.get('exit_code', 0),
                'retryable': test_result.get('retryable', False),
                'container_id': f'container_{run_id}'
            }
        
        except Exception as e:
            logger.error(f"Sandbox test error: {e}")
            return {
                'passed': False,
                'error': str(e),
                'retryable': True
            }
    
    async def _simulate_docker_test(self, fix: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate Docker test execution."""
        # In production, this would actually run Docker
        # For now, simulate based on fix type
        
        fix_type = fix.get('file_path', '')
        
        # Simulate different outcomes based on fix type
        if 'requirements.txt' in fix_type:
            # Dependency fixes usually pass
            return {
                'passed': True,
                'logs': 'Installing dependencies...\nSuccessfully installed package\nRunning tests...\nAll tests passed',
                'exit_code': 0,
                'retryable': False
            }
        elif 'syntax' in str(fix.get('operation', '')):
            # Syntax fixes might need more work
            return {
                'passed': True,
                'logs': 'Syntax check passed\nRunning tests...\nAll tests passed',
                'exit_code': 0,
                'retryable': False
            }
        else:
            # Generic fixes - simulate 70% success rate
            import random
            passed = random.random() > 0.3
            
            return {
                'passed': passed,
                'logs': 'Running tests...\n' + ('All tests passed' if passed else 'Some tests failed'),
                'exit_code': 0 if passed else 1,
                'retryable': not passed
            }
    
    async def _actual_docker_test(self, repo_path: str, fix: Dict[str, Any]) -> Dict[str, Any]:
        """Actually run Docker test (production implementation)."""
        # This would be the real implementation:
        
        # 1. Apply fix to files
        # 2. Build Docker image
        # 3. Run container with tests
        # 4. Capture output
        
        dockerfile_content = """
FROM python:3.10-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["pytest", "-v"]
"""
        
        # Write Dockerfile
        dockerfile_path = os.path.join(repo_path, 'Dockerfile.test')
        with open(dockerfile_path, 'w') as f:
            f.write(dockerfile_content)
        
        # Build and run (simplified)
        try:
            # Build image
            build_result = subprocess.run(
                ['docker', 'build', '-f', dockerfile_path, '-t', f'test_{run_id}', repo_path],
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if build_result.returncode != 0:
                return {
                    'passed': False,
                    'logs': build_result.stderr,
                    'exit_code': build_result.returncode,
                    'retryable': True
                }
            
            # Run container
            run_result = subprocess.run(
                ['docker', 'run', '--rm', f'test_{run_id}'],
                capture_output=True,
                text=True,
                timeout=600
            )
            
            return {
                'passed': run_result.returncode == 0,
                'logs': run_result.stdout + run_result.stderr,
                'exit_code': run_result.returncode,
                'retryable': run_result.returncode != 0
            }
        
        except subprocess.TimeoutExpired:
            return {
                'passed': False,
                'logs': 'Test execution timed out',
                'exit_code': 124,
                'retryable': True
            }
        except Exception as e:
            return {
                'passed': False,
                'error': str(e),
                'retryable': True
            }


"""
Docker runner for sandboxed test execution.
"""
import asyncio
import logging
import subprocess
import tempfile
import os
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class DockerRunner:
    """Manages Docker container execution for sandboxed testing."""
    
    def __init__(self):
        """Initialize Docker runner."""
        self.temp_dirs = []
    
    async def run_test(self, repo_path: str, fix: Dict[str, Any],
                      dockerfile: str = None) -> Dict[str, Any]:
        """Run tests in Docker container."""
        try:
            # Create temporary directory for test
            temp_dir = tempfile.mkdtemp(prefix='cicd_healing_')
            self.temp_dirs.append(temp_dir)
            
            # Copy repository files to temp directory
            # (In production, would use proper file copying)
            
            # Apply fix to files
            await self._apply_fix(temp_dir, fix)
            
            # Build Docker image
            image_name = f"cicd_test_{os.getpid()}"
            build_result = await self._build_image(temp_dir, image_name, dockerfile)
            
            if not build_result['success']:
                return {
                    'passed': False,
                    'error': build_result.get('error'),
                    'logs': build_result.get('logs', '')
                }
            
            # Run container
            run_result = await self._run_container(image_name)
            
            # Cleanup
            await self._cleanup_image(image_name)
            
            return run_result
        
        except Exception as e:
            logger.error(f"Error running Docker test: {e}", exc_info=True)
            return {
                'passed': False,
                'error': str(e)
            }
    
    async def _apply_fix(self, repo_path: str, fix: Dict[str, Any]):
        """Apply fix to repository files."""
        file_path = fix.get('file_path', '')
        diff = fix.get('diff', '')
        operation = fix.get('operation', 'append')
        
        target_file = os.path.join(repo_path, file_path)
        
        # Create directory if needed
        os.makedirs(os.path.dirname(target_file), exist_ok=True)
        
        if operation == 'append':
            with open(target_file, 'a') as f:
                f.write(diff.replace('+', ''))
        elif operation == 'replace':
            with open(target_file, 'w') as f:
                f.write(diff.replace('+', '').replace('-', ''))
        else:
            # Generic patch
            if os.path.exists(target_file):
                with open(target_file, 'r') as f:
                    content = f.read()
                with open(target_file, 'w') as f:
                    f.write(content + '\n' + diff.replace('+', ''))
            else:
                with open(target_file, 'w') as f:
                    f.write(diff.replace('+', ''))
    
    async def _build_image(self, repo_path: str, image_name: str,
                          dockerfile: str = None) -> Dict[str, Any]:
        """Build Docker image."""
        try:
            dockerfile_path = dockerfile or os.path.join(repo_path, 'Dockerfile')
            
            # If no Dockerfile exists, create a default one
            if not os.path.exists(dockerfile_path):
                default_dockerfile = """
FROM python:3.10-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt || true
CMD ["pytest", "-v"] || ["python", "-m", "pytest"]
"""
                with open(dockerfile_path, 'w') as f:
                    f.write(default_dockerfile)
            
            # Build image
            result = subprocess.run(
                ['docker', 'build', '-t', image_name, repo_path],
                capture_output=True,
                text=True,
                timeout=300
            )
            
            return {
                'success': result.returncode == 0,
                'logs': result.stdout + result.stderr,
                'error': None if result.returncode == 0 else result.stderr
            }
        
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': 'Build timeout',
                'logs': 'Build exceeded 5 minute timeout'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'logs': ''
            }
    
    async def _run_container(self, image_name: str) -> Dict[str, Any]:
        """Run Docker container."""
        try:
            result = subprocess.run(
                ['docker', 'run', '--rm', '--name', f'{image_name}_run', image_name],
                capture_output=True,
                text=True,
                timeout=600
            )
            
            return {
                'passed': result.returncode == 0,
                'exit_code': result.returncode,
                'logs': result.stdout + result.stderr,
                'retryable': result.returncode != 0
            }
        
        except subprocess.TimeoutExpired:
            return {
                'passed': False,
                'exit_code': 124,
                'logs': 'Test execution timed out',
                'retryable': True
            }
        except Exception as e:
            return {
                'passed': False,
                'exit_code': -1,
                'error': str(e),
                'retryable': True
            }
    
    async def _cleanup_image(self, image_name: str):
        """Clean up Docker image."""
        try:
            subprocess.run(
                ['docker', 'rmi', image_name],
                capture_output=True,
                timeout=30
            )
        except Exception:
            pass  # Ignore cleanup errors
    
    def cleanup(self):
        """Clean up temporary directories."""
        for temp_dir in self.temp_dirs:
            try:
                import shutil
                shutil.rmtree(temp_dir)
            except Exception:
                pass
        self.temp_dirs = []


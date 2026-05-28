"""
GitHub API client for interacting with GitHub repositories.
"""
import logging
from typing import Dict, Any, Optional
import aiohttp
import os

logger = logging.getLogger(__name__)

class GitHubClient:
    """Client for GitHub API operations."""
    
    def __init__(self, token: Optional[str] = None):
        """Initialize GitHub client."""
        self.token = token or os.getenv('GITHUB_TOKEN', '')
        self.base_url = 'https://api.github.com'
        self.headers = {
            'Authorization': f'token {self.token}',
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'CI-CD-Healing-Agent'
        }
    
    async def create_branch(self, repository: str, base_branch: str,
                           branch_name: str) -> Dict[str, Any]:
        """Create a new branch from base branch."""
        try:
            # Get SHA of base branch
            async with aiohttp.ClientSession() as session:
                url = f"{self.base_url}/repos/{repository}/git/ref/heads/{base_branch}"
                async with session.get(url, headers=self.headers) as response:
                    if response.status != 200:
                        return {'success': False, 'error': f"Failed to get base branch: {response.status}"}
                    
                    data = await response.json()
                    base_sha = data['object']['sha']
                
                # Create new branch
                url = f"{self.base_url}/repos/{repository}/git/refs"
                payload = {
                    'ref': f'refs/heads/{branch_name}',
                    'sha': base_sha
                }
                
                async with session.post(url, headers=self.headers, json=payload) as response:
                    if response.status in [201, 422]:  # 422 means branch already exists
                        return {'success': True, 'branch_name': branch_name}
                    else:
                        error_text = await response.text()
                        return {'success': False, 'error': f"Failed to create branch: {error_text}"}
        
        except Exception as e:
            logger.error(f"Error creating branch: {e}")
            return {'success': False, 'error': str(e)}
    
    async def apply_fix(self, repository: str, branch_name: str, file_path: str,
                       diff: str, operation: str) -> Dict[str, Any]:
        """Apply fix to a file in the repository."""
        try:
            async with aiohttp.ClientSession() as session:
                # Get current file content
                url = f"{self.base_url}/repos/{repository}/contents/{file_path}"
                params = {'ref': branch_name}
                
                async with session.get(url, headers=self.headers, params=params) as response:
                    if response.status == 404:
                        # File doesn't exist, create it
                        content = diff.replace('+', '').replace('-', '')
                        encoded_content = content.encode('utf-8')
                        import base64
                        content_b64 = base64.b64encode(encoded_content).decode('utf-8')
                        
                        payload = {
                            'message': f'Apply CI/CD fix: {file_path}',
                            'content': content_b64,
                            'branch': branch_name
                        }
                    else:
                        # File exists, update it
                        data = await response.json()
                        current_content = data.get('content', '')
                        current_sha = data.get('sha', '')
                        
                        # Decode base64 content
                        import base64
                        decoded = base64.b64decode(current_content).decode('utf-8')
                        
                        # Apply diff (simplified)
                        if operation == 'append':
                            new_content = decoded + '\n' + diff.replace('+', '')
                        elif operation == 'replace':
                            # This is simplified - real implementation would parse diff properly
                            new_content = diff.replace('-', '').replace('+', '')
                        else:
                            new_content = decoded + '\n' + diff.replace('+', '')
                        
                        encoded_content = new_content.encode('utf-8')
                        content_b64 = base64.b64encode(encoded_content).decode('utf-8')
                        
                        payload = {
                            'message': f'Apply CI/CD fix: {file_path}',
                            'content': content_b64,
                            'sha': current_sha,
                            'branch': branch_name
                        }
                    
                    # Update/create file
                    async with session.put(url, headers=self.headers, json=payload) as put_response:
                        if put_response.status in [200, 201]:
                            result_data = await put_response.json()
                            return {
                                'success': True,
                                'commit_sha': result_data['commit']['sha'],
                                'file_path': file_path
                            }
                        else:
                            error_text = await put_response.text()
                            return {'success': False, 'error': f"Failed to apply fix: {error_text}"}
        
        except Exception as e:
            logger.error(f"Error applying fix: {e}")
            return {'success': False, 'error': str(e)}
    
    async def create_pull_request(self, repository: str, base_branch: str,
                                 branch_name: str, title: str, body: str) -> Dict[str, Any]:
        """Create a pull request."""
        try:
            async with aiohttp.ClientSession() as session:
                url = f"{self.base_url}/repos/{repository}/pulls"
                payload = {
                    'title': title,
                    'body': body,
                    'head': branch_name,
                    'base': base_branch
                }
                
                async with session.post(url, headers=self.headers, json=payload) as response:
                    if response.status == 201:
                        data = await response.json()
                        return {
                            'success': True,
                            'pr_number': data['number'],
                            'pr_url': data['html_url']
                        }
                    else:
                        error_text = await response.text()
                        return {'success': False, 'error': f"Failed to create PR: {error_text}"}
        
        except Exception as e:
            logger.error(f"Error creating PR: {e}")
            return {'success': False, 'error': str(e)}
    
    async def trigger_workflow(self, repository: str, workflow_name: str,
                              branch_name: str) -> Dict[str, Any]:
        """Trigger a workflow run."""
        try:
            async with aiohttp.ClientSession() as session:
                # First, get workflow ID
                url = f"{self.base_url}/repos/{repository}/actions/workflows"
                async with session.get(url, headers=self.headers) as response:
                    if response.status != 200:
                        return {'success': False, 'error': f"Failed to get workflows: {response.status}"}
                    
                    data = await response.json()
                    workflows = data.get('workflows', [])
                    
                    # Find workflow by name
                    workflow = None
                    for wf in workflows:
                        if wf['name'] == workflow_name or workflow_name in wf['name']:
                            workflow = wf
                            break
                    
                    if not workflow:
                        return {'success': False, 'error': f"Workflow '{workflow_name}' not found"}
                    
                    workflow_id = workflow['id']
                
                # Trigger workflow
                url = f"{self.base_url}/repos/{repository}/actions/workflows/{workflow_id}/dispatches"
                payload = {
                    'ref': branch_name
                }
                
                async with session.post(url, headers=self.headers, json=payload) as response:
                    if response.status == 204:
                        return {
                            'success': True,
                            'workflow_run_id': f'workflow_{workflow_id}'
                        }
                    else:
                        error_text = await response.text()
                        return {'success': False, 'error': f"Failed to trigger workflow: {error_text}"}
        
        except Exception as e:
            logger.error(f"Error triggering workflow: {e}")
            return {'success': False, 'error': str(e)}
    
    async def get_logs(self, logs_url: str) -> Optional[str]:
        """Fetch logs from GitHub."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(logs_url, headers=self.headers) as response:
                    if response.status == 200:
                        return await response.text()
                    return None
        except Exception as e:
            logger.error(f"Error fetching logs: {e}")
            return None


"""
Fix Generator Agent: Generates deterministic fixes using templates.
"""
import json
import os
import logging
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class FixGeneratorAgent:
    """Generates fixes using predefined templates."""
    
    def __init__(self, db):
        """Initialize fix generator agent."""
        self.db = db
        self.templates = self._load_templates()
    
    def _load_templates(self) -> Dict[str, Any]:
        """Load fix templates from JSON file."""
        template_path = os.path.join(
            os.path.dirname(__file__),
            '..',
            'templates',
            'fix_templates.json'
        )
        
        try:
            with open(template_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning(f"Templates file not found at {template_path}, using defaults")
            return self._get_default_templates()
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing templates: {e}")
            return self._get_default_templates()
    
    def _get_default_templates(self) -> Dict[str, Any]:
        """Return default fix templates."""
        return {
            "add_dependency": {
                "strategy": "append_to_requirements",
                "file": "requirements.txt",
                "template": "{package}",
                "version_detection": "from_error_message"
            },
            "fix_syntax": {
                "strategy": "patch_file",
                "rules": ["case_sensitive", "preserve_indentation"]
            },
            "fix_test": {
                "strategy": "patch_file",
                "rules": ["preserve_test_structure"]
            },
            "fix_build": {
                "strategy": "patch_file",
                "rules": ["preserve_yaml_structure"]
            },
            "fix_permissions": {
                "strategy": "add_chmod_command",
                "file": ".github/workflows/*.yml",
                "template": "chmod +x {file_path}"
            },
            "increase_timeout": {
                "strategy": "update_yaml_value",
                "file_pattern": "*.yml",
                "key": "timeout-minutes",
                "default_value": 30
            },
            "generic_fix": {
                "strategy": "patch_file",
                "rules": ["minimal_change"]
            }
        }
    
    async def process(self, run_id: str, root_cause: Dict[str, Any]) -> Dict[str, Any]:
        """Generate fix based on root cause."""
        start_time = datetime.now()
        
        try:
            strategy = root_cause.get('strategy')
            error_type = root_cause.get('error_type')
            error_details = root_cause.get('error_details')
            
            if not strategy:
                return {'error': 'No strategy provided'}
            
            # Get template for strategy
            template = self.templates.get(strategy, self.templates.get('generic_fix'))
            
            # Generate fix based on strategy
            fix = await self._generate_fix(strategy, template, root_cause, error_details)
            
            if not fix:
                return {'error': 'Failed to generate fix'}
            
            # Save fix to database
            self.db.save_fix(
                run_id=run_id,
                fix_type=error_type,
                file_path=fix.get('file_path', ''),
                diff=fix.get('diff', ''),
                template_used=strategy
            )
            
            result = {
                'fix': fix,
                'strategy': strategy,
                'template': template,
                'confidence': root_cause.get('confidence', 0.5)
            }
            
            self.db.add_agent_log(
                run_id=run_id,
                agent_name='fix_generator',
                state='FIX_GENERATED',
                input_data={'strategy': strategy, 'error_type': error_type},
                output_data=result,
                execution_time_ms=int((datetime.now() - start_time).total_seconds() * 1000)
            )
            
            return result
        
        except Exception as e:
            logger.error(f"Fix generator agent error: {e}", exc_info=True)
            self.db.add_agent_log(
                run_id=run_id,
                agent_name='fix_generator',
                state='FIX_GENERATED',
                error_message=str(e)
            )
            return {'error': str(e)}
    
    async def _generate_fix(self, strategy: str, template: Dict[str, Any],
                           root_cause: Dict[str, Any], error_details: str) -> Optional[Dict[str, Any]]:
        """Generate fix based on strategy and template."""
        
        if strategy == 'add_dependency':
            return self._generate_dependency_fix(template, root_cause, error_details)
        elif strategy == 'fix_syntax':
            return self._generate_syntax_fix(template, root_cause, error_details)
        elif strategy == 'fix_test':
            return self._generate_test_fix(template, root_cause, error_details)
        elif strategy == 'fix_build':
            return self._generate_build_fix(template, root_cause, error_details)
        elif strategy == 'fix_permissions':
            return self._generate_permission_fix(template, root_cause, error_details)
        elif strategy == 'increase_timeout':
            return self._generate_timeout_fix(template, root_cause, error_details)
        else:
            return self._generate_generic_fix(template, root_cause, error_details)
    
    def _generate_dependency_fix(self, template: Dict[str, Any],
                                 root_cause: Dict[str, Any], error_details: str) -> Dict[str, Any]:
        """Generate fix for missing dependency."""
        # Extract package name from error details
        package_name = error_details or 'unknown-package'
        
        # Clean package name (remove quotes, etc.)
        package_name = package_name.strip("'\"")
        
        file_path = template.get('file', 'requirements.txt')
        template_str = template.get('template', '{package}')
        
        # Generate line to add
        line_to_add = template_str.format(package=package_name)
        
        # Create diff
        diff = f"+{line_to_add}\n"
        
        return {
            'file_path': file_path,
            'diff': diff,
            'operation': 'append',
            'content': line_to_add
        }
    
    def _generate_syntax_fix(self, template: Dict[str, Any],
                            root_cause: Dict[str, Any], error_details: str) -> Dict[str, Any]:
        """Generate fix for syntax error."""
        # For syntax errors, we'd need to analyze the actual file
        # This is a simplified version
        context = root_cause.get('context', {})
        line_content = context.get('line_content', '')
        
        # Basic syntax fixes (simplified)
        fixed_line = line_content
        
        # Example: fix common indentation
        if 'IndentationError' in str(root_cause.get('error_message', '')):
            # Add proper indentation (simplified)
            fixed_line = '    ' + line_content.lstrip()
        
        diff = f"-{line_content}\n+{fixed_line}\n"
        
        return {
            'file_path': 'unknown.py',  # Would be determined from context
            'diff': diff,
            'operation': 'replace',
            'line_number': context.get('line_number', 0)
        }
    
    def _generate_test_fix(self, template: Dict[str, Any],
                          root_cause: Dict[str, Any], error_details: str) -> Dict[str, Any]:
        """Generate fix for test failure."""
        # Test fixes are complex and would require analyzing the test file
        # This is a placeholder
        return {
            'file_path': 'test_file.py',
            'diff': '# Test fix would be generated here\n',
            'operation': 'patch',
            'note': 'Test fix requires file analysis'
        }
    
    def _generate_build_fix(self, template: Dict[str, Any],
                           root_cause: Dict[str, Any], error_details: str) -> Dict[str, Any]:
        """Generate fix for build error."""
        return {
            'file_path': 'Dockerfile',
            'diff': '# Build fix would be generated here\n',
            'operation': 'patch',
            'note': 'Build fix requires analysis'
        }
    
    def _generate_permission_fix(self, template: Dict[str, Any],
                                root_cause: Dict[str, Any], error_details: str) -> Dict[str, Any]:
        """Generate fix for permission error."""
        file_path = template.get('file', '.github/workflows/main.yml')
        template_str = template.get('template', 'chmod +x {file_path}')
        
        # Extract file path from error if available
        target_file = error_details or 'script.sh'
        command = template_str.format(file_path=target_file)
        
        return {
            'file_path': file_path,
            'diff': f"+{command}\n",
            'operation': 'append',
            'content': command
        }
    
    def _generate_timeout_fix(self, template: Dict[str, Any],
                             root_cause: Dict[str, Any], error_details: str) -> Dict[str, Any]:
        """Generate fix for timeout error."""
        file_path = template.get('file_pattern', '*.yml')
        key = template.get('key', 'timeout-minutes')
        default_value = template.get('default_value', 30)
        
        # Create YAML patch
        diff = f"+{key}: {default_value}\n"
        
        return {
            'file_path': file_path,
            'diff': diff,
            'operation': 'update',
            'key': key,
            'value': default_value
        }
    
    def _generate_generic_fix(self, template: Dict[str, Any],
                             root_cause: Dict[str, Any], error_details: str) -> Dict[str, Any]:
        """Generate generic fix."""
        return {
            'file_path': 'unknown',
            'diff': '# Generic fix placeholder\n',
            'operation': 'patch',
            'note': 'Generic fix - requires manual review'
        }


"""
Database models and connection management for CI/CD Healing Agent.
"""
import sqlite3
from datetime import datetime
from typing import Optional, Dict, Any
from contextlib import contextmanager
import json

class Database:
    """SQLite database manager with connection pooling."""
    
    def __init__(self, db_path: str = "cicd_healing.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Pipeline runs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS pipeline_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT UNIQUE NOT NULL,
                    repository TEXT NOT NULL,
                    workflow_name TEXT,
                    branch TEXT,
                    commit_sha TEXT,
                    status TEXT NOT NULL,
                    current_state TEXT NOT NULL,
                    confidence_score REAL DEFAULT 0.0,
                    retry_count INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP,
                    metadata TEXT
                )
            """)
            
            # Agent logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS agent_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL,
                    agent_name TEXT NOT NULL,
                    state TEXT NOT NULL,
                    input_data TEXT,
                    output_data TEXT,
                    error_message TEXT,
                    execution_time_ms INTEGER,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (run_id) REFERENCES pipeline_runs(run_id)
                )
            """)
            
            # Fixes table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS fixes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL,
                    fix_type TEXT NOT NULL,
                    file_path TEXT,
                    diff TEXT,
                    template_used TEXT,
                    sandbox_test_result TEXT,
                    sandbox_test_logs TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (run_id) REFERENCES pipeline_runs(run_id)
                )
            """)
            
            # Pull requests table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS pull_requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL,
                    pr_number INTEGER,
                    pr_url TEXT,
                    branch_name TEXT,
                    status TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    merged_at TIMESTAMP,
                    FOREIGN KEY (run_id) REFERENCES pipeline_runs(run_id)
                )
            """)
            
            conn.commit()
    
    @contextmanager
    def _get_connection(self):
        """Get database connection with context manager."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def create_pipeline_run(self, run_id: str, repository: str, workflow_name: str = None,
                           branch: str = None, commit_sha: str = None, metadata: Dict = None) -> int:
        """Create a new pipeline run record."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO pipeline_runs 
                (run_id, repository, workflow_name, branch, commit_sha, status, current_state, metadata)
                VALUES (?, ?, ?, ?, ?, 'active', 'RECEIVED', ?)
            """, (run_id, repository, workflow_name, branch, commit_sha, 
                  json.dumps(metadata or {})))
            conn.commit()
            return cursor.lastrowid
    
    def update_pipeline_state(self, run_id: str, state: str, status: str = None,
                             confidence_score: float = None, metadata: Dict = None):
        """Update pipeline run state."""
        updates = ["current_state = ?", "updated_at = CURRENT_TIMESTAMP"]
        params = [state]
        
        if status:
            updates.append("status = ?")
            params.append(status)
        
        if confidence_score is not None:
            updates.append("confidence_score = ?")
            params.append(confidence_score)
        
        if metadata:
            updates.append("metadata = ?")
            params.append(json.dumps(metadata))
        
        if status == 'completed':
            updates.append("completed_at = CURRENT_TIMESTAMP")
        
        params.append(run_id)
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(f"""
                UPDATE pipeline_runs 
                SET {', '.join(updates)}
                WHERE run_id = ?
            """, params)
            conn.commit()
    
    def increment_retry_count(self, run_id: str):
        """Increment retry count for a pipeline run."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE pipeline_runs 
                SET retry_count = retry_count + 1, updated_at = CURRENT_TIMESTAMP
                WHERE run_id = ?
            """, (run_id,))
            conn.commit()
    
    def add_agent_log(self, run_id: str, agent_name: str, state: str,
                     input_data: Dict = None, output_data: Dict = None,
                     error_message: str = None, execution_time_ms: int = None):
        """Log agent execution."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO agent_logs 
                (run_id, agent_name, state, input_data, output_data, error_message, execution_time_ms)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (run_id, agent_name, state,
                  json.dumps(input_data) if input_data else None,
                  json.dumps(output_data) if output_data else None,
                  error_message, execution_time_ms))
            conn.commit()
    
    def save_fix(self, run_id: str, fix_type: str, file_path: str, diff: str,
                template_used: str, sandbox_test_result: str = None,
                sandbox_test_logs: str = None):
        """Save a generated fix."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO fixes 
                (run_id, fix_type, file_path, diff, template_used, sandbox_test_result, sandbox_test_logs)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (run_id, fix_type, file_path, diff, template_used,
                  sandbox_test_result, sandbox_test_logs))
            conn.commit()
            return cursor.lastrowid
    
    def save_pull_request(self, run_id: str, pr_number: int, pr_url: str,
                          branch_name: str, status: str = "open"):
        """Save pull request information."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO pull_requests 
                (run_id, pr_number, pr_url, branch_name, status)
                VALUES (?, ?, ?, ?, ?)
            """, (run_id, pr_number, pr_url, branch_name, status))
            conn.commit()
    
    def get_pipeline_run(self, run_id: str) -> Optional[Dict[str, Any]]:
        """Get pipeline run by ID."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM pipeline_runs WHERE run_id = ?", (run_id,))
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None
    
    def get_agent_logs(self, run_id: str) -> list:
        """Get all agent logs for a pipeline run."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM agent_logs 
                WHERE run_id = ? 
                ORDER BY timestamp ASC
            """, (run_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_fixes(self, run_id: str) -> list:
        """Get all fixes for a pipeline run."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM fixes 
                WHERE run_id = ? 
                ORDER BY created_at ASC
            """, (run_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_all_runs(self, limit: int = 100) -> list:
        """Get all pipeline runs."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM pipeline_runs 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]


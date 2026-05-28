import React, { useEffect, useState } from 'react'
import { getRuns, getRunLogs } from '../services/api'

function AgentLogs() {
  const [runs, setRuns] = useState([])
  const [selectedRun, setSelectedRun] = useState(null)
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadRuns()
  }, [])

  useEffect(() => {
    if (selectedRun) {
      loadLogs(selectedRun)
    }
  }, [selectedRun])

  const loadRuns = async () => {
    try {
      const data = await getRuns(50)
      setRuns(data.runs || [])
      setLoading(false)
    } catch (error) {
      console.error('Error loading runs:', error)
      setLoading(false)
    }
  }

  const loadLogs = async (runId) => {
    try {
      const data = await getRunLogs(runId)
      setLogs(data.logs || [])
    } catch (error) {
      console.error('Error loading logs:', error)
    }
  }

  const agentColors = {
    observer: 'bg-blue-100 text-blue-800',
    log_analysis: 'bg-purple-100 text-purple-800',
    root_cause: 'bg-yellow-100 text-yellow-800',
    fix_generator: 'bg-green-100 text-green-800',
    test_validator: 'bg-orange-100 text-orange-800',
    pr_manager: 'bg-teal-100 text-teal-800',
    retry_policy: 'bg-pink-100 text-pink-800',
  }

  if (loading) {
    return <div className="text-center py-12">Loading...</div>
  }

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Agent Logs</h2>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Runs List */}
        <div className="lg:col-span-1">
          <div className="bg-white rounded-lg shadow">
            <div className="px-6 py-4 border-b">
              <h3 className="text-lg font-semibold">Pipeline Runs</h3>
            </div>
            <div className="max-h-96 overflow-y-auto">
              {runs.map((run) => (
                <div
                  key={run.id}
                  onClick={() => setSelectedRun(run.run_id)}
                  className={`px-6 py-4 border-b cursor-pointer hover:bg-gray-50 ${
                    selectedRun === run.run_id ? 'bg-blue-50' : ''
                  }`}
                >
                  <div className="text-sm font-mono text-gray-900">
                    {run.run_id?.substring(0, 12)}...
                  </div>
                  <div className="text-xs text-gray-500 mt-1">
                    {run.repository}
                  </div>
                  <div className="text-xs text-gray-400 mt-1">
                    {new Date(run.created_at).toLocaleString()}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Logs View */}
        <div className="lg:col-span-3">
          {selectedRun ? (
            <div className="bg-white rounded-lg shadow">
              <div className="px-6 py-4 border-b">
                <h3 className="text-lg font-semibold">Agent Execution Logs</h3>
                <div className="text-sm text-gray-500 mt-1">
                  Run ID: {selectedRun.substring(0, 16)}...
                </div>
              </div>
              <div className="p-6 space-y-4 max-h-96 overflow-y-auto">
                {logs.length > 0 ? (
                  logs.map((log, index) => (
                    <div key={index} className="border-l-4 border-gray-200 pl-4 py-2">
                      <div className="flex items-center justify-between mb-2">
                        <div className="flex items-center space-x-2">
                          <span className={`px-2 py-1 text-xs font-semibold rounded ${agentColors[log.agent_name] || 'bg-gray-100 text-gray-800'}`}>
                            {log.agent_name}
                          </span>
                          <span className="text-xs text-gray-500">{log.state}</span>
                        </div>
                        <div className="text-xs text-gray-400">
                          {log.execution_time_ms ? `${log.execution_time_ms}ms` : ''}
                        </div>
                      </div>
                      <div className="text-xs text-gray-600">
                        {new Date(log.timestamp).toLocaleString()}
                      </div>
                      {log.error_message && (
                        <div className="mt-2 text-sm text-red-600 bg-red-50 p-2 rounded">
                          Error: {log.error_message}
                        </div>
                      )}
                      {log.output_data && (
                        <details className="mt-2">
                          <summary className="text-xs text-gray-500 cursor-pointer">View Output</summary>
                          <pre className="mt-2 text-xs bg-gray-50 p-2 rounded overflow-x-auto">
                            {JSON.stringify(log.output_data, null, 2)}
                          </pre>
                        </details>
                      )}
                    </div>
                  ))
                ) : (
                  <div className="text-center text-gray-500 py-8">
                    No logs available for this run
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="bg-white rounded-lg shadow p-12 text-center text-gray-500">
              Select a pipeline run to view agent logs
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default AgentLogs


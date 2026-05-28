import React, { useEffect, useState } from 'react'
import { getRuns, getRunFixes } from '../services/api'

function DiffViewer() {
  const [runs, setRuns] = useState([])
  const [selectedRun, setSelectedRun] = useState(null)
  const [fixes, setFixes] = useState([])
  const [selectedFix, setSelectedFix] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadRuns()
  }, [])

  useEffect(() => {
    if (selectedRun) {
      loadFixes(selectedRun)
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

  const loadFixes = async (runId) => {
    try {
      const data = await getRunFixes(runId)
      setFixes(data.fixes || [])
      if (data.fixes && data.fixes.length > 0) {
        setSelectedFix(data.fixes[0])
      }
    } catch (error) {
      console.error('Error loading fixes:', error)
    }
  }

  const renderDiff = (diff) => {
    if (!diff) return <div className="text-gray-500">No diff available</div>

    const lines = diff.split('\n')
    return (
      <div className="font-mono text-sm">
        {lines.map((line, index) => {
          if (line.startsWith('+')) {
            return (
              <div key={index} className="bg-green-50 text-green-800 py-1 px-2">
                {line}
              </div>
            )
          } else if (line.startsWith('-')) {
            return (
              <div key={index} className="bg-red-50 text-red-800 py-1 px-2">
                {line}
              </div>
            )
          } else {
            return (
              <div key={index} className="text-gray-700 py-1 px-2">
                {line || ' '}
              </div>
            )
          }
        })}
      </div>
    )
  }

  if (loading) {
    return <div className="text-center py-12">Loading...</div>
  }

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Diff Viewer</h2>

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
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Fixes List */}
        {selectedRun && (
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow">
              <div className="px-6 py-4 border-b">
                <h3 className="text-lg font-semibold">Fixes</h3>
                <div className="text-xs text-gray-500 mt-1">
                  {fixes.length} fix(es)
                </div>
              </div>
              <div className="max-h-96 overflow-y-auto">
                {fixes.length > 0 ? (
                  fixes.map((fix, index) => (
                    <div
                      key={index}
                      onClick={() => setSelectedFix(fix)}
                      className={`px-6 py-4 border-b cursor-pointer hover:bg-gray-50 ${
                        selectedFix?.id === fix.id ? 'bg-blue-50' : ''
                      }`}
                    >
                      <div className="text-sm font-medium text-gray-900">
                        {fix.file_path || 'Unknown file'}
                      </div>
                      <div className="text-xs text-gray-500 mt-1">
                        {fix.fix_type}
                      </div>
                      <div className="text-xs text-gray-400 mt-1">
                        {new Date(fix.created_at).toLocaleString()}
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="px-6 py-4 text-sm text-gray-500">
                    No fixes available
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Diff View */}
        <div className="lg:col-span-2">
          {selectedFix ? (
            <div className="bg-white rounded-lg shadow">
              <div className="px-6 py-4 border-b">
                <h3 className="text-lg font-semibold">Diff</h3>
                <div className="text-sm text-gray-500 mt-1">
                  File: {selectedFix.file_path}
                </div>
                <div className="text-xs text-gray-400 mt-1">
                  Type: {selectedFix.fix_type} | Template: {selectedFix.template_used}
                </div>
              </div>
              <div className="p-6 overflow-x-auto">
                {renderDiff(selectedFix.diff)}
              </div>
              {selectedFix.sandbox_test_result && (
                <div className="px-6 py-4 border-t bg-gray-50">
                  <div className="text-sm font-semibold mb-2">Sandbox Test Result</div>
                  <div className={`inline-block px-3 py-1 rounded text-sm ${
                    selectedFix.sandbox_test_result === 'passed'
                      ? 'bg-green-100 text-green-800'
                      : 'bg-red-100 text-red-800'
                  }`}>
                    {selectedFix.sandbox_test_result}
                  </div>
                  {selectedFix.sandbox_test_logs && (
                    <details className="mt-2">
                      <summary className="text-xs text-gray-500 cursor-pointer">View Test Logs</summary>
                      <pre className="mt-2 text-xs bg-white p-2 rounded border overflow-x-auto">
                        {selectedFix.sandbox_test_logs}
                      </pre>
                    </details>
                  )}
                </div>
              )}
            </div>
          ) : (
            <div className="bg-white rounded-lg shadow p-12 text-center text-gray-500">
              {selectedRun ? 'Select a fix to view diff' : 'Select a pipeline run to view fixes'}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default DiffViewer


import React, { useEffect, useState } from 'react'
import { getRuns, getRun } from '../services/api'
import { useWebSocket } from '../services/WebSocketService'

const STATE_COLORS = {
  RECEIVED: 'bg-blue-500',
  LOG_PARSED: 'bg-blue-600',
  ROOT_CAUSE_IDENTIFIED: 'bg-purple-500',
  FIX_GENERATED: 'bg-yellow-500',
  SANDBOX_TESTED: 'bg-orange-500',
  PR_CREATED: 'bg-green-500',
  PIPELINE_RETRIED: 'bg-teal-500',
  COMPLETED: 'bg-green-600',
  FAILED: 'bg-red-500',
}

function PipelineTimeline() {
  const [runs, setRuns] = useState([])
  const [selectedRun, setSelectedRun] = useState(null)
  const [runDetails, setRunDetails] = useState(null)
  const [loading, setLoading] = useState(true)
  const { messages } = useWebSocket()

  useEffect(() => {
    loadRuns()
    const interval = setInterval(loadRuns, 5000)
    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    if (selectedRun) {
      loadRunDetails(selectedRun)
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

  const loadRunDetails = async (runId) => {
    try {
      const data = await getRun(runId)
      setRunDetails(data)
    } catch (error) {
      console.error('Error loading run details:', error)
    }
  }

  const getStateOrder = (state) => {
    const order = [
      'RECEIVED',
      'LOG_PARSED',
      'ROOT_CAUSE_IDENTIFIED',
      'FIX_GENERATED',
      'SANDBOX_TESTED',
      'PR_CREATED',
      'PIPELINE_RETRIED',
      'COMPLETED',
      'FAILED',
    ]
    return order.indexOf(state) !== -1 ? order.indexOf(state) : 999
  }

  const getStates = () => {
    return [
      'RECEIVED',
      'LOG_PARSED',
      'ROOT_CAUSE_IDENTIFIED',
      'FIX_GENERATED',
      'SANDBOX_TESTED',
      'PR_CREATED',
      'PIPELINE_RETRIED',
      'COMPLETED',
    ]
  }

  if (loading) {
    return <div className="text-center py-12">Loading...</div>
  }

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Pipeline Timeline</h2>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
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
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="text-sm font-mono text-gray-900">
                        {run.run_id?.substring(0, 12)}...
                      </div>
                      <div className="text-xs text-gray-500 mt-1">
                        {run.repository}
                      </div>
                    </div>
                    <div className={`w-3 h-3 rounded-full ${STATE_COLORS[run.current_state] || 'bg-gray-400'}`}></div>
                  </div>
                  <div className="mt-2 text-xs text-gray-500">
                    {new Date(run.created_at).toLocaleString()}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Timeline View */}
        <div className="lg:col-span-2">
          {selectedRun && runDetails ? (
            <div className="bg-white rounded-lg shadow p-6">
              <div className="mb-6">
                <h3 className="text-lg font-semibold mb-2">Run: {selectedRun.substring(0, 16)}...</h3>
                <div className="text-sm text-gray-500">
                  Repository: {runDetails.run?.repository}
                </div>
              </div>

              {/* State Timeline */}
              <div className="relative">
                {getStates().map((state, index) => {
                  const isActive = getStateOrder(runDetails.run?.current_state) >= index
                  const isCurrent = runDetails.run?.current_state === state
                  
                  return (
                    <div key={state} className="flex items-center mb-6">
                      <div className="flex-shrink-0 w-8 h-8 flex items-center justify-center">
                        <div
                          className={`w-4 h-4 rounded-full ${
                            isActive ? STATE_COLORS[state] : 'bg-gray-300'
                          } ${isCurrent ? 'ring-4 ring-blue-200' : ''}`}
                        ></div>
                      </div>
                      <div className="ml-4 flex-1">
                        <div className={`text-sm font-medium ${isActive ? 'text-gray-900' : 'text-gray-400'}`}>
                          {state.replace(/_/g, ' ')}
                        </div>
                        {isCurrent && (
                          <div className="text-xs text-blue-600 mt-1">Current State</div>
                        )}
                      </div>
                      {index < getStates().length - 1 && (
                        <div className={`absolute left-4 w-0.5 h-12 ${
                          isActive ? STATE_COLORS[state] : 'bg-gray-300'
                        }`} style={{ marginTop: '2rem' }}></div>
                      )}
                    </div>
                  )
                })}
              </div>

              {/* Run Details */}
              <div className="mt-8 space-y-4">
                <div>
                  <h4 className="text-sm font-semibold text-gray-700 mb-2">Details</h4>
                  <div className="bg-gray-50 rounded p-4 space-y-2 text-sm">
                    <div><span className="font-medium">Status:</span> {runDetails.run?.status}</div>
                    <div><span className="font-medium">Confidence:</span> {((runDetails.run?.confidence_score || 0) * 100).toFixed(0)}%</div>
                    <div><span className="font-medium">Retries:</span> {runDetails.run?.retry_count || 0}</div>
                    <div><span className="font-medium">Created:</span> {new Date(runDetails.run?.created_at).toLocaleString()}</div>
                  </div>
                </div>

                {runDetails.fixes && runDetails.fixes.length > 0 && (
                  <div>
                    <h4 className="text-sm font-semibold text-gray-700 mb-2">Fixes Applied</h4>
                    <div className="bg-gray-50 rounded p-4 space-y-2">
                      {runDetails.fixes.map((fix, idx) => (
                        <div key={idx} className="text-sm">
                          <div className="font-medium">{fix.file_path}</div>
                          <div className="text-gray-600 text-xs mt-1">{fix.fix_type}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="bg-white rounded-lg shadow p-12 text-center text-gray-500">
              Select a pipeline run to view timeline
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default PipelineTimeline


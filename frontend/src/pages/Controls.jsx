import React, { useState, useEffect } from 'react'

function Controls() {
  const [autoFixEnabled, setAutoFixEnabled] = useState(true)
  const [retryLimit, setRetryLimit] = useState(3)
  const [confidenceThreshold, setConfidenceThreshold] = useState(70)
  const [webhookUrl, setWebhookUrl] = useState('')

  useEffect(() => {
    // Load settings from localStorage or API
    const saved = localStorage.getItem('cicd_healing_settings')
    if (saved) {
      const settings = JSON.parse(saved)
      setAutoFixEnabled(settings.autoFixEnabled ?? true)
      setRetryLimit(settings.retryLimit ?? 3)
      setConfidenceThreshold(settings.confidenceThreshold ?? 70)
    }

    // Generate webhook URL
    const baseUrl = window.location.origin.replace(':3000', ':8000')
    setWebhookUrl(`${baseUrl}/webhook/github`)
  }, [])

  const saveSettings = () => {
    const settings = {
      autoFixEnabled,
      retryLimit,
      confidenceThreshold,
    }
    localStorage.setItem('cicd_healing_settings', JSON.stringify(settings))
    // In production, would also save to backend
    alert('Settings saved!')
  }

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Controls</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Auto-Fix Toggle */}
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-lg font-semibold">Auto-Fix</h3>
              <p className="text-sm text-gray-500 mt-1">
                Automatically generate and apply fixes for CI/CD failures
              </p>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                checked={autoFixEnabled}
                onChange={(e) => setAutoFixEnabled(e.target.checked)}
                className="sr-only peer"
              />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
            </label>
          </div>
          <div className="text-xs text-gray-400">
            {autoFixEnabled ? 'Auto-fix is enabled' : 'Auto-fix is disabled'}
          </div>
        </div>

        {/* Retry Limit */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-4">Retry Limit</h3>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Maximum retries per pipeline: {retryLimit}
              </label>
              <input
                type="range"
                min="0"
                max="10"
                value={retryLimit}
                onChange={(e) => setRetryLimit(parseInt(e.target.value))}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
              />
            </div>
            <div className="text-xs text-gray-500">
              Prevents infinite retry loops. Set to 0 to disable retries.
            </div>
          </div>
        </div>

        {/* Confidence Threshold */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-4">Confidence Threshold</h3>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Minimum confidence: {confidenceThreshold}%
              </label>
              <input
                type="range"
                min="0"
                max="100"
                value={confidenceThreshold}
                onChange={(e) => setConfidenceThreshold(parseInt(e.target.value))}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
              />
            </div>
            <div className="text-xs text-gray-500">
              Only apply fixes with confidence above this threshold.
            </div>
          </div>
        </div>

        {/* Webhook Configuration */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-4">GitHub Webhook</h3>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Webhook URL
              </label>
              <div className="flex">
                <input
                  type="text"
                  value={webhookUrl}
                  readOnly
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-l-md text-sm"
                />
                <button
                  onClick={() => {
                    navigator.clipboard.writeText(webhookUrl)
                    alert('Webhook URL copied to clipboard!')
                  }}
                  className="px-4 py-2 bg-blue-600 text-white rounded-r-md hover:bg-blue-700 text-sm"
                >
                  Copy
                </button>
              </div>
            </div>
            <div className="text-xs text-gray-500">
              Configure this URL in your GitHub repository settings under Webhooks.
              Events: workflow_run, check_run
            </div>
          </div>
        </div>
      </div>

      {/* Save Button */}
      <div className="flex justify-end">
        <button
          onClick={saveSettings}
          className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 font-medium"
        >
          Save Settings
        </button>
      </div>

      {/* Instructions */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-blue-900 mb-4">Setup Instructions</h3>
        <ol className="list-decimal list-inside space-y-2 text-sm text-blue-800">
          <li>Copy the webhook URL above</li>
          <li>Go to your GitHub repository → Settings → Webhooks</li>
          <li>Click "Add webhook"</li>
          <li>Paste the URL in the "Payload URL" field</li>
          <li>Set Content type to "application/json"</li>
          <li>Select events: "workflow_run" and "check_run"</li>
          <li>Click "Add webhook"</li>
          <li>Configure auto-fix settings above</li>
        </ol>
      </div>
    </div>
  )
}

export default Controls


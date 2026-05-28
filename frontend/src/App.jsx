import React from 'react'
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import Overview from './pages/Overview'
import PipelineTimeline from './pages/PipelineTimeline'
import AgentLogs from './pages/AgentLogs'
import DiffViewer from './pages/DiffViewer'
import Controls from './pages/Controls'
import { WebSocketProvider } from './services/WebSocketService'

function App() {
  return (
    <WebSocketProvider>
      <Router>
        <div className="min-h-screen bg-gray-50">
          <nav className="bg-white shadow-sm border-b">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
              <div className="flex justify-between h-16">
                <div className="flex">
                  <div className="flex-shrink-0 flex items-center">
                    <h1 className="text-xl font-bold text-gray-900">
                      🤖 CI/CD Healing Agent
                    </h1>
                  </div>
                  <div className="hidden sm:ml-6 sm:flex sm:space-x-8">
                    <Link
                      to="/"
                      className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                    >
                      Overview
                    </Link>
                    <Link
                      to="/timeline"
                      className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                    >
                      Timeline
                    </Link>
                    <Link
                      to="/logs"
                      className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                    >
                      Agent Logs
                    </Link>
                    <Link
                      to="/diff"
                      className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                    >
                      Diff Viewer
                    </Link>
                    <Link
                      to="/controls"
                      className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                    >
                      Controls
                    </Link>
                  </div>
                </div>
              </div>
            </div>
          </nav>

          <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
            <Routes>
              <Route path="/" element={<Overview />} />
              <Route path="/timeline" element={<PipelineTimeline />} />
              <Route path="/logs" element={<AgentLogs />} />
              <Route path="/diff" element={<DiffViewer />} />
              <Route path="/controls" element={<Controls />} />
            </Routes>
          </main>
        </div>
      </Router>
    </WebSocketProvider>
  )
}

export default App


import { useEffect, useState } from 'react'
import { evaluationAPI } from '../services/api'
import Layout from '../components/Layout'

export default function Evaluation() {
  const [stats, setStats] = useState(null)
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([evaluationAPI.stats(), evaluationAPI.logs()])
      .then(([statsRes, logsRes]) => {
        setStats(statsRes.data)
        setLogs(logsRes.data)
      })
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600" />
        </div>
      </Layout>
    )
  }

  const statCards = [
    { label: 'Total Responses', value: stats?.total_responses, icon: '💬' },
    { label: 'Overall Score', value: `${stats?.overall_score}/5`, icon: '⭐' },
    { label: 'Avg Accuracy', value: `${stats?.average_accuracy}/5`, icon: '🎯' },
    { label: 'Hallucination Rate', value: `${stats?.hallucination_rate}%`, icon: '⚠️' },
    { label: 'Incorrect Responses', value: stats?.incorrect_responses, icon: '❌' },
    { label: 'Avg Helpfulness', value: `${stats?.average_helpfulness}/5`, icon: '💡' },
  ]

  return (
    <Layout>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Response Evaluation</h1>
        <p className="text-gray-500 mt-1">Monitor assistant response quality and user feedback</p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-8">
        {statCards.map(({ label, value, icon }) => (
          <div key={label} className="card text-center">
            <div className="text-2xl mb-2">{icon}</div>
            <p className="text-xl font-bold text-gray-900">{value ?? '—'}</p>
            <p className="text-xs text-gray-500 mt-1">{label}</p>
          </div>
        ))}
      </div>

      <div className="card">
        <h2 className="text-lg font-semibold mb-4">Response History</h2>
        {logs.length === 0 ? (
          <p className="text-gray-400 text-center py-8">No interactions yet. Use smart finance features to see logs here.</p>
        ) : (
          <div className="space-y-4 max-h-96 overflow-y-auto">
            {logs.map((log) => (
              <div key={log.id} className="p-4 bg-gray-50 rounded-lg border border-gray-100">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-medium px-2 py-1 bg-primary-100 text-primary-700 rounded-full">{log.module}</span>
                  <span className="text-xs text-gray-400">{new Date(log.created_at).toLocaleString()}</span>
                </div>
                <p className="text-xs text-gray-500 mb-1"><strong>Prompt:</strong> {log.prompt.slice(0, 120)}...</p>
                <p className="text-xs text-gray-700"><strong>Response:</strong> {log.response.slice(0, 200)}...</p>
                {log.rating_accuracy && (
                  <div className="flex gap-4 mt-2 text-xs text-gray-500">
                    <span>Accuracy: {'★'.repeat(log.rating_accuracy)}</span>
                    <span>Helpfulness: {'★'.repeat(log.rating_helpfulness)}</span>
                    <span>Correctness: {'★'.repeat(log.rating_correctness)}</span>
                    {log.is_hallucination && <span className="text-red-600 font-medium">Flagged</span>}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </Layout>
  )
}

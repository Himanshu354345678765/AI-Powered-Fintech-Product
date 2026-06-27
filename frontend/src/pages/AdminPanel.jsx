import { useEffect, useState } from 'react'
import { adminAPI } from '../services/api'
import Layout from '../components/Layout'

export default function AdminPanel() {
  const [stats, setStats] = useState(null)
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([adminAPI.stats(), adminAPI.insightLogs()])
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

  return (
    <Layout>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Admin Panel</h1>
        <p className="text-gray-500 mt-1">Platform-wide statistics and monitoring</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6 mb-8">
        {[
          { label: 'Total Users', value: stats?.total_users, icon: '👥', color: 'bg-blue-50 text-blue-700' },
          { label: 'Total Transactions', value: stats?.total_transactions, icon: '💳', color: 'bg-green-50 text-green-700' },
          { label: 'Avg Health Score', value: stats?.average_health_score, icon: '❤️', color: 'bg-red-50 text-red-700' },
          { label: 'Fraud Alerts', value: stats?.fraud_alerts, icon: '🚨', color: 'bg-orange-50 text-orange-700' },
          { label: 'Total Responses', value: stats?.total_insight_responses, icon: '💬', color: 'bg-purple-50 text-purple-700' },
        ].map(({ label, value, icon, color }) => (
          <div key={label} className="card">
            <div className={`w-10 h-10 rounded-lg flex items-center justify-center text-xl mb-3 ${color}`}>{icon}</div>
            <p className="text-2xl font-bold">{value ?? 0}</p>
            <p className="text-sm text-gray-500 mt-1">{label}</p>
          </div>
        ))}
      </div>

      <div className="card">
        <h2 className="text-lg font-semibold mb-4">Recent Insight Logs (All Users)</h2>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                {['ID', 'User', 'Module', 'Prompt', 'Rated', 'Flagged', 'Date'].map((h) => (
                  <th key={h} className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {logs.slice(0, 20).map((log) => (
                <tr key={log.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm">{log.id}</td>
                  <td className="px-4 py-3 text-sm">{log.user_id}</td>
                  <td className="px-4 py-3"><span className="text-xs px-2 py-1 bg-gray-100 rounded-full">{log.module}</span></td>
                  <td className="px-4 py-3 text-sm text-gray-600 max-w-xs truncate">{log.prompt.slice(0, 60)}...</td>
                  <td className="px-4 py-3 text-sm">{log.rating_accuracy ? `${log.rating_accuracy}/5` : '—'}</td>
                  <td className="px-4 py-3 text-sm">{log.is_hallucination ? 'Yes' : 'No'}</td>
                  <td className="px-4 py-3 text-sm text-gray-500">{new Date(log.created_at).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </Layout>
  )
}

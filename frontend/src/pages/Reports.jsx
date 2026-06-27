import { useState } from 'react'
import { reportAPI } from '../services/api'
import Layout from '../components/Layout'
import toast from 'react-hot-toast'

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

export default function Reports() {
  const now = new Date()
  const [month, setMonth] = useState(now.getMonth() + 1)
  const [year, setYear] = useState(now.getFullYear())
  const [report, setReport] = useState(null)
  const [loading, setLoading] = useState(false)

  const generateReport = async () => {
    setLoading(true)
    try {
      const { data } = await reportAPI.monthly({ month, year })
      setReport(data)
    } catch {
      toast.error('Failed to generate report')
    } finally {
      setLoading(false)
    }
  }

  const exportPDF = async () => {
    try {
      const { data } = await reportAPI.exportPDF({ month, year })
      const url = window.URL.createObjectURL(new Blob([data], { type: 'application/pdf' }))
      const a = document.createElement('a')
      a.href = url
      a.download = `finance_report_${year}_${String(month).padStart(2, '0')}.pdf`
      a.click()
      window.URL.revokeObjectURL(url)
      toast.success('PDF downloaded!')
    } catch {
      toast.error('PDF export failed')
    }
  }

  const fmt = (n) => `$${(n || 0).toLocaleString('en-US', { minimumFractionDigits: 2 })}`

  return (
    <Layout>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Financial Reports</h1>
        <p className="text-gray-500 mt-1">Generate monthly reports with smart recommendations</p>
      </div>

      <div className="card mb-6">
        <div className="flex flex-wrap items-end gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Month</label>
            <select value={month} onChange={(e) => setMonth(Number(e.target.value))} className="input-field w-40">
              {MONTHS.map((m, i) => <option key={i} value={i + 1}>{m}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Year</label>
            <select value={year} onChange={(e) => setYear(Number(e.target.value))} className="input-field w-32">
              {[2024, 2025, 2026].map((y) => <option key={y} value={y}>{y}</option>)}
            </select>
          </div>
          <button onClick={generateReport} disabled={loading} className="btn-primary">
            {loading ? 'Generating...' : '📊 Generate Report'}
          </button>
          {report && (
            <button onClick={exportPDF} className="btn-secondary">
              📄 Export PDF
            </button>
          )}
        </div>
      </div>

      {report && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            {[
              { label: 'Total Income', value: fmt(report.total_income), color: 'text-green-600' },
              { label: 'Total Expenses', value: fmt(report.total_expenses), color: 'text-red-600' },
              { label: 'Net Savings', value: fmt(report.savings), color: 'text-blue-600' },
              { label: 'Savings Rate', value: `${report.savings_rate}%`, color: 'text-purple-600' },
            ].map(({ label, value, color }) => (
              <div key={label} className="card text-center">
                <p className="text-sm text-gray-500">{label}</p>
                <p className={`text-xl font-bold mt-1 ${color}`}>{value}</p>
              </div>
            ))}
          </div>

          {report.category_breakdown?.length > 0 && (
            <div className="card">
              <h2 className="text-lg font-semibold mb-4">Expense Breakdown</h2>
              <div className="space-y-3">
                {report.category_breakdown.map((cat) => (
                  <div key={cat.category}>
                    <div className="flex justify-between text-sm mb-1">
                      <span>{cat.category}</span>
                      <span className="font-semibold">{fmt(cat.total)} ({cat.count} txns)</span>
                    </div>
                    <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-primary-500 rounded-full"
                        style={{ width: `${Math.min(100, (cat.total / report.total_expenses) * 100)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {report.recommendations?.length > 0 && (
            <div className="card">
              <h2 className="text-lg font-semibold mb-4">Smart Recommendations</h2>
              <ul className="space-y-3">
                {report.recommendations.map((rec, i) => (
                  <li key={i} className="flex gap-3 p-3 bg-primary-50 rounded-lg">
                    <span className="text-primary-600 font-bold">{i + 1}.</span>
                    <span className="text-sm text-gray-700">{rec}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </Layout>
  )
}

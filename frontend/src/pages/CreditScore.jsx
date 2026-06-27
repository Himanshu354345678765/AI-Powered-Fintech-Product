import { useState } from 'react'
import { creditAPI } from '../services/api'
import Layout from '../components/Layout'
import toast from 'react-hot-toast'

const EMPTY = { income: '', loan_amount: '', existing_debt: '', emi: '', credit_history: 'good' }

export default function CreditScore() {
  const [form, setForm] = useState(EMPTY)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const { data } = await creditAPI.predict({
        income: parseFloat(form.income),
        loan_amount: parseFloat(form.loan_amount),
        existing_debt: parseFloat(form.existing_debt),
        emi: parseFloat(form.emi),
        credit_history: form.credit_history,
      })
      setResult(data)
    } catch {
      toast.error('Credit score prediction failed')
    } finally {
      setLoading(false)
    }
  }

  const scoreColor = (score) => {
    if (score >= 750) return 'text-green-600'
    if (score >= 670) return 'text-blue-600'
    if (score >= 580) return 'text-yellow-600'
    return 'text-red-600'
  }

  const ratingBadge = (rating) => {
    const colors = { Excellent: 'bg-green-100 text-green-700', Good: 'bg-blue-100 text-blue-700', Fair: 'bg-yellow-100 text-yellow-700', Poor: 'bg-red-100 text-red-700' }
    return colors[rating] || 'bg-gray-100 text-gray-700'
  }

  return (
    <Layout>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Credit Score Predictor</h1>
        <p className="text-gray-500 mt-1">ML-powered credit score estimation using Gradient Boosting</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">Financial Profile</h2>
          <form onSubmit={handleSubmit} className="space-y-4">
            {[
              { key: 'income', label: 'Annual Income ($)', placeholder: '75000' },
              { key: 'loan_amount', label: 'Loan Amount ($)', placeholder: '200000' },
              { key: 'existing_debt', label: 'Existing Debt ($)', placeholder: '15000' },
              { key: 'emi', label: 'Monthly EMI ($)', placeholder: '500' },
            ].map(({ key, label, placeholder }) => (
              <div key={key}>
                <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
                <input type="number" step="0.01" value={form[key]} onChange={(e) => setForm({ ...form, [key]: e.target.value })} className="input-field" required placeholder={placeholder} />
              </div>
            ))}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Credit History</label>
              <select value={form.credit_history} onChange={(e) => setForm({ ...form, credit_history: e.target.value })} className="input-field">
                {['excellent', 'good', 'fair', 'poor'].map((h) => <option key={h} value={h}>{h.charAt(0).toUpperCase() + h.slice(1)}</option>)}
              </select>
            </div>
            <button type="submit" disabled={loading} className="btn-primary w-full">
              {loading ? 'Predicting...' : '📈 Predict Credit Score'}
            </button>
          </form>
        </div>

        {result && (
          <div className="space-y-4">
            <div className="card text-center">
              <p className="text-sm text-gray-500 mb-2">Estimated Credit Score</p>
              <p className={`text-6xl font-bold ${scoreColor(result.estimated_score)}`}>{result.estimated_score}</p>
              <span className={`inline-block mt-3 px-4 py-1 rounded-full text-sm font-semibold ${ratingBadge(result.rating)}`}>
                {result.rating}
              </span>
              <div className="mt-4 relative h-4 bg-gray-200 rounded-full overflow-hidden">
                <div className="absolute inset-y-0 left-0 bg-gradient-to-r from-red-500 via-yellow-500 to-green-500 rounded-full" style={{ width: `${((result.estimated_score - 300) / 550) * 100}%` }} />
              </div>
              <div className="flex justify-between text-xs text-gray-400 mt-1">
                <span>300</span><span>850</span>
              </div>
            </div>

            <div className="card">
              <h3 className="font-semibold mb-3">Key Factors</h3>
              <ul className="space-y-2">
                {result.factors.map((f, i) => (
                  <li key={i} className="text-sm text-gray-700 flex gap-2"><span>•</span>{f}</li>
                ))}
              </ul>
            </div>

            <div className="card">
              <h3 className="font-semibold text-green-700 mb-3">Recommendations</h3>
              <ul className="space-y-2">
                {result.recommendations.map((r, i) => (
                  <li key={i} className="text-sm text-gray-700 flex gap-2"><span>💡</span>{r}</li>
                ))}
              </ul>
            </div>
          </div>
        )}
      </div>
    </Layout>
  )
}

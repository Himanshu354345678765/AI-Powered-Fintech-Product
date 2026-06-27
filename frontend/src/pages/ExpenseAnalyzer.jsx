import { useState } from 'react'
import { insightsAPI } from '../services/api'
import Layout from '../components/Layout'
import RatingWidget from '../components/RatingWidget'
import toast from 'react-hot-toast'

export default function ExpenseAnalyzer() {
  const [expenses, setExpenses] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleAnalyze = async (e) => {
    e.preventDefault()
    if (!expenses.trim()) return
    setLoading(true)
    try {
      const { data } = await insightsAPI.analyzeExpenses({ expenses })
      setResult(data)
    } catch {
      toast.error('Analysis failed. Check your API key configuration.')
    } finally {
      setLoading(false)
    }
  }

  const scoreColor = (score) => {
    if (score >= 80) return 'text-green-600 bg-green-100'
    if (score >= 60) return 'text-yellow-600 bg-yellow-100'
    return 'text-red-600 bg-red-100'
  }

  return (
    <Layout>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Expense Analyzer</h1>
        <p className="text-gray-500 mt-1">Get smart insights into your spending habits</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">Enter Your Expenses</h2>
          <form onSubmit={handleAnalyze}>
            <textarea
              value={expenses}
              onChange={(e) => setExpenses(e.target.value)}
              className="input-field h-48 resize-none"
              placeholder="Describe your recent expenses, e.g.:&#10;- $45 on groceries at Walmart&#10;- $120 dinner at restaurant&#10;- $30 Netflix subscription&#10;- $200 Uber rides this week"
              required
            />
            <button type="submit" disabled={loading} className="btn-primary mt-4 w-full">
              {loading ? 'Analyzing...' : '🔍 Analyze Expenses'}
            </button>
          </form>
        </div>

        {result && (
          <div className="space-y-4">
            <div className="card text-center">
              <p className="text-sm text-gray-500 mb-2">Financial Health Score</p>
              <div className={`inline-flex items-center justify-center w-24 h-24 rounded-full text-3xl font-bold ${scoreColor(result.health_score)}`}>
                {result.health_score}
              </div>
              <p className="text-sm text-gray-500 mt-2">out of 100</p>
            </div>

            <div className="card">
              <h3 className="font-semibold mb-2">Analysis</h3>
              <p className="text-gray-700 text-sm whitespace-pre-wrap">{result.analysis}</p>
            </div>

            {result.unnecessary_expenses?.length > 0 && (
              <div className="card">
                <h3 className="font-semibold text-red-700 mb-2">⚠️ Unnecessary Expenses</h3>
                <ul className="space-y-1">
                  {result.unnecessary_expenses.map((item, i) => (
                    <li key={i} className="text-sm text-gray-700 flex gap-2"><span>•</span>{item}</li>
                  ))}
                </ul>
              </div>
            )}

            {result.savings_suggestions?.length > 0 && (
              <div className="card">
                <h3 className="font-semibold text-green-700 mb-2">💡 Savings Suggestions</h3>
                <ul className="space-y-1">
                  {result.savings_suggestions.map((item, i) => (
                    <li key={i} className="text-sm text-gray-700 flex gap-2"><span>•</span>{item}</li>
                  ))}
                </ul>
              </div>
            )}

            {result.risky_patterns?.length > 0 && (
              <div className="card">
                <h3 className="font-semibold text-orange-700 mb-2">🚨 Risky Patterns</h3>
                <ul className="space-y-1">
                  {result.risky_patterns.map((item, i) => (
                    <li key={i} className="text-sm text-gray-700 flex gap-2"><span>•</span>{item}</li>
                  ))}
                </ul>
              </div>
            )}

            {result.log_id && <RatingWidget logId={result.log_id} />}
          </div>
        )}
      </div>
    </Layout>
  )
}

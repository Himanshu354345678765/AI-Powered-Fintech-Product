import { useState } from 'react'
import { insightsAPI } from '../services/api'
import Layout from '../components/Layout'
import RatingWidget from '../components/RatingWidget'
import toast from 'react-hot-toast'

export default function BudgetPlanner() {
  const [form, setForm] = useState({ income: '', financial_goals: '', fixed_expenses: '' })
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const { data } = await insightsAPI.budgetPlanner({
        income: parseFloat(form.income),
        financial_goals: form.financial_goals,
        fixed_expenses: form.fixed_expenses,
      })
      setResult(data)
    } catch {
      toast.error('Budget planning failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Layout>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Budget Planner</h1>
        <p className="text-gray-500 mt-1">Get a personalized monthly budget and savings plan</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">Your Financial Details</h2>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Monthly Income ($)</label>
              <input type="number" step="0.01" value={form.income} onChange={(e) => setForm({ ...form, income: e.target.value })} className="input-field" required placeholder="5000" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Financial Goals</label>
              <textarea value={form.financial_goals} onChange={(e) => setForm({ ...form, financial_goals: e.target.value })} className="input-field h-24 resize-none" required placeholder="Save for a house down payment, pay off student loans, build emergency fund..." />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Fixed Expenses</label>
              <textarea value={form.fixed_expenses} onChange={(e) => setForm({ ...form, fixed_expenses: e.target.value })} className="input-field h-24 resize-none" required placeholder="Rent: $1500, Utilities: $200, Insurance: $150, Car payment: $350..." />
            </div>
            <button type="submit" disabled={loading} className="btn-primary w-full">
              {loading ? 'Generating Plan...' : '📋 Generate Budget Plan'}
            </button>
          </form>
        </div>

        {result && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="card text-center">
                <p className="text-sm text-gray-500">Daily Limit</p>
                <p className="text-2xl font-bold text-primary-600">${result.daily_spending_limit?.toFixed(0)}</p>
              </div>
              <div className="card text-center">
                <p className="text-sm text-gray-500">Invest %</p>
                <p className="text-2xl font-bold text-green-600">{result.investment_percentage?.toFixed(0)}%</p>
              </div>
            </div>

            {Object.keys(result.monthly_budget || {}).length > 0 && (
              <div className="card">
                <h3 className="font-semibold mb-3">Monthly Budget Allocation</h3>
                <div className="space-y-2">
                  {Object.entries(result.monthly_budget).map(([cat, amt]) => (
                    <div key={cat} className="flex justify-between items-center">
                      <span className="text-sm text-gray-700">{cat}</span>
                      <span className="text-sm font-semibold">${Number(amt).toLocaleString()}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="card">
              <h3 className="font-semibold mb-2">Savings Plan</h3>
              <p className="text-sm text-gray-700 whitespace-pre-wrap">{result.savings_plan}</p>
            </div>

            <div className="card">
              <h3 className="font-semibold mb-2">Emergency Fund</h3>
              <p className="text-sm text-gray-700 whitespace-pre-wrap">{result.emergency_fund}</p>
            </div>

            <div className="card">
              <h3 className="font-semibold mb-2">Full Plan</h3>
              <p className="text-sm text-gray-700 whitespace-pre-wrap">{result.full_plan}</p>
            </div>

            {result.log_id && <RatingWidget logId={result.log_id} />}
          </div>
        )}
      </div>
    </Layout>
  )
}

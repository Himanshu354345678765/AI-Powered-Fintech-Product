import { useState } from 'react'
import { fraudAPI } from '../services/api'
import Layout from '../components/Layout'
import toast from 'react-hot-toast'

const EMPTY = { amount: '', merchant: '', location: '', time: '', device: 'Mobile', transaction_type: 'Purchase' }

export default function FraudDetection() {
  const [form, setForm] = useState(EMPTY)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const { data } = await fraudAPI.check({ ...form, amount: parseFloat(form.amount) })
      setResult(data)
    } catch {
      toast.error('Fraud check failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Layout>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Fraud Detection</h1>
        <p className="text-gray-500 mt-1">ML-powered transaction fraud analysis using Random Forest</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">Transaction Details</h2>
          <form onSubmit={handleSubmit} className="space-y-4">
            {[
              { key: 'amount', label: 'Amount ($)', type: 'number', placeholder: '250.00' },
              { key: 'merchant', label: 'Merchant', type: 'text', placeholder: 'Amazon' },
              { key: 'location', label: 'Location', type: 'text', placeholder: 'New York' },
              { key: 'time', label: 'Time', type: 'text', placeholder: '14:30 or 02:30 AM' },
            ].map(({ key, label, type, placeholder }) => (
              <div key={key}>
                <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
                <input type={type} value={form[key]} onChange={(e) => setForm({ ...form, [key]: e.target.value })} className="input-field" required placeholder={placeholder} />
              </div>
            ))}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Device</label>
              <select value={form.device} onChange={(e) => setForm({ ...form, device: e.target.value })} className="input-field">
                {['Mobile', 'Desktop', 'ATM', 'POS', 'Unknown Device'].map((d) => <option key={d}>{d}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Transaction Type</label>
              <select value={form.transaction_type} onChange={(e) => setForm({ ...form, transaction_type: e.target.value })} className="input-field">
                {['Purchase', 'Transfer', 'Withdrawal', 'Online Payment'].map((t) => <option key={t}>{t}</option>)}
              </select>
            </div>
            <button type="submit" disabled={loading} className="btn-primary w-full">
              {loading ? 'Analyzing...' : '🛡️ Check Transaction'}
            </button>
          </form>
        </div>

        {result && (
          <div className="space-y-4">
            <div className={`card text-center border-2 ${result.prediction === 'Safe' ? 'border-green-300 bg-green-50' : 'border-red-300 bg-red-50'}`}>
              <div className="text-5xl mb-3">{result.prediction === 'Safe' ? '✅' : '🚨'}</div>
              <h2 className={`text-2xl font-bold ${result.prediction === 'Safe' ? 'text-green-700' : 'text-red-700'}`}>
                {result.prediction}
              </h2>
              <p className="text-gray-600 mt-2">Confidence: <span className="font-bold">{result.confidence}%</span></p>
              <div className="mt-4 bg-white rounded-full h-3 overflow-hidden">
                <div
                  className={`h-full rounded-full transition-all ${result.prediction === 'Safe' ? 'bg-green-500' : 'bg-red-500'}`}
                  style={{ width: `${result.confidence}%` }}
                />
              </div>
            </div>

            {result.risk_factors?.length > 0 && (
              <div className="card">
                <h3 className="font-semibold text-orange-700 mb-3">Risk Factors Detected</h3>
                <ul className="space-y-2">
                  {result.risk_factors.map((f, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-gray-700">
                      <span className="text-orange-500">⚠</span>{f}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            <div className="card bg-gray-50">
              <p className="text-xs text-gray-500">
                Model: Random Forest Classifier trained on synthetic transaction data.
                Features: amount, merchant, location, time, device, transaction type.
              </p>
            </div>
          </div>
        )}
      </div>
    </Layout>
  )
}

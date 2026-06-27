import { useEffect, useState } from 'react'
import { Chart as ChartJS, ArcElement, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend } from 'chart.js'
import { Doughnut, Bar } from 'react-chartjs-2'
import { dashboardAPI } from '../services/api'
import StatCard from '../components/StatCard'
import Layout from '../components/Layout'

ChartJS.register(ArcElement, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend)

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
const CATEGORY_COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4', '#f97316', '#6b7280']

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    dashboardAPI.get()
      .then(({ data }) => setStats(data))
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  const fmt = (n) => `$${(n || 0).toLocaleString('en-US', { minimumFractionDigits: 2 })}`

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600" />
        </div>
      </Layout>
    )
  }

  const categoryData = {
    labels: stats?.category_breakdown?.map((c) => c.category) || [],
    datasets: [{
      data: stats?.category_breakdown?.map((c) => c.total) || [],
      backgroundColor: CATEGORY_COLORS,
      borderWidth: 0,
    }],
  }

  const trendData = {
    labels: stats?.monthly_trend?.map((t) => `${MONTHS[t.month - 1]} ${t.year}`) || [],
    datasets: [
      {
        label: 'Income',
        data: stats?.monthly_trend?.map((t) => t.income) || [],
        backgroundColor: '#10b981',
        borderRadius: 6,
      },
      {
        label: 'Expenses',
        data: stats?.monthly_trend?.map((t) => t.expenses) || [],
        backgroundColor: '#ef4444',
        borderRadius: 6,
      },
    ],
  }

  return (
    <Layout>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-500 mt-1">Your financial overview for this month</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard title="Current Balance" value={fmt(stats?.current_balance)} icon="💰" color="primary" />
        <StatCard title="Monthly Income" value={fmt(stats?.monthly_income)} icon="📈" color="green" />
        <StatCard title="Monthly Expenses" value={fmt(stats?.monthly_expenses)} icon="📉" color="red" />
        <StatCard title="Savings" value={fmt(stats?.savings)} icon="🏦" color="yellow" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">Spending by Category</h2>
          {stats?.category_breakdown?.length > 0 ? (
            <div className="h-64 flex items-center justify-center">
              <Doughnut data={categoryData} options={{ maintainAspectRatio: false, plugins: { legend: { position: 'right' } } }} />
            </div>
          ) : (
            <p className="text-gray-400 text-center py-12">No expense data yet. Add transactions to see charts.</p>
          )}
        </div>

        <div className="card">
          <h2 className="text-lg font-semibold mb-4">Income vs Expenses (6 Months)</h2>
          <div className="h-64">
            <Bar
              data={trendData}
              options={{
                maintainAspectRatio: false,
                plugins: { legend: { position: 'top' } },
                scales: { y: { beginAtZero: true } },
              }}
            />
          </div>
        </div>
      </div>
    </Layout>
  )
}

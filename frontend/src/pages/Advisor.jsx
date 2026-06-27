import { useState, useRef, useEffect } from 'react'
import { insightsAPI } from '../services/api'
import Layout from '../components/Layout'
import RatingWidget from '../components/RatingWidget'
import toast from 'react-hot-toast'

const SUGGESTIONS = [
  'Can I afford a bike?',
  'How much should I save each month?',
  'How can I reduce my expenses?',
  'Is my spending healthy?',
  'Should I invest or save more?',
]

export default function Advisor() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: "Hello! I'm your personal financial advisor. Ask me anything about your finances — I have access to your transaction data and can give personalized advice." },
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [lastLogId, setLastLogId] = useState(null)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const sendMessage = async (text) => {
    if (!text.trim() || loading) return
    setMessages((prev) => [...prev, { role: 'user', content: text }])
    setInput('')
    setLoading(true)
    try {
      const { data } = await insightsAPI.advisor({ message: text })
      setMessages((prev) => [...prev, { role: 'assistant', content: data.reply }])
      setLastLogId(data.log_id)
    } catch {
      toast.error('Failed to get response')
      setMessages((prev) => [...prev, { role: 'assistant', content: 'Sorry, I encountered an error. Please try again.' }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <Layout>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Financial Advisor</h1>
        <p className="text-gray-500 mt-1">Ask questions about your finances — powered by your real data</p>
      </div>

      <div className="card flex flex-col h-[calc(100vh-220px)]">
        <div className="flex-1 overflow-y-auto space-y-4 mb-4">
          {messages.map((msg, i) => (
            <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-[80%] px-4 py-3 rounded-2xl text-sm whitespace-pre-wrap ${
                msg.role === 'user'
                  ? 'bg-primary-600 text-white rounded-br-sm'
                  : 'bg-gray-100 text-gray-800 rounded-bl-sm'
              }`}>
                {msg.content}
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex justify-start">
              <div className="bg-gray-100 px-4 py-3 rounded-2xl rounded-bl-sm">
                <div className="flex gap-1">
                  {[0, 1, 2].map((i) => (
                    <div key={i} className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: `${i * 150}ms` }} />
                  ))}
                </div>
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <div className="flex flex-wrap gap-2 mb-3">
          {SUGGESTIONS.map((s) => (
            <button key={s} onClick={() => sendMessage(s)} className="text-xs px-3 py-1.5 bg-primary-50 text-primary-700 rounded-full hover:bg-primary-100 transition-colors">
              {s}
            </button>
          ))}
        </div>

        <form onSubmit={(e) => { e.preventDefault(); sendMessage(input) }} className="flex gap-2">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            className="input-field flex-1"
            placeholder="Ask about your finances..."
            disabled={loading}
          />
          <button type="submit" disabled={loading || !input.trim()} className="btn-primary px-6">
            Send
          </button>
        </form>
      </div>

      {lastLogId && (
        <div className="mt-4">
          <RatingWidget logId={lastLogId} />
        </div>
      )}
    </Layout>
  )
}

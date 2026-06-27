import { useState } from 'react'
import { evaluationAPI } from '../services/api'
import toast from 'react-hot-toast'

export default function RatingWidget({ logId }) {
  const [ratings, setRatings] = useState({ accuracy: 0, helpfulness: 0, correctness: 0 })
  const [isHallucination, setIsHallucination] = useState(false)
  const [submitted, setSubmitted] = useState(false)

  const StarRow = ({ label, field }) => (
    <div className="flex items-center gap-2">
      <span className="text-sm text-gray-600 w-28">{label}</span>
      {[1, 2, 3, 4, 5].map((star) => (
        <button
          key={star}
          type="button"
          onClick={() => setRatings((r) => ({ ...r, [field]: star }))}
          className={`text-xl transition-colors ${
            star <= ratings[field] ? 'text-yellow-400' : 'text-gray-300 hover:text-yellow-200'
          }`}
        >
          ★
        </button>
      ))}
    </div>
  )

  const handleSubmit = async () => {
    if (!ratings.accuracy || !ratings.helpfulness || !ratings.correctness) {
      toast.error('Please rate all categories')
      return
    }
    try {
      await evaluationAPI.rate({
        log_id: logId,
        rating_accuracy: ratings.accuracy,
        rating_helpfulness: ratings.helpfulness,
        rating_correctness: ratings.correctness,
        is_hallucination: isHallucination,
      })
      setSubmitted(true)
      toast.success('Rating saved!')
    } catch {
      toast.error('Failed to save rating')
    }
  }

  if (submitted) {
    return (
      <div className="mt-4 p-3 bg-green-50 rounded-lg text-green-700 text-sm">
        ✓ Thank you for your feedback!
      </div>
    )
  }

  return (
    <div className="mt-4 p-4 bg-gray-50 rounded-lg border border-gray-200">
      <p className="text-sm font-medium text-gray-700 mb-3">Rate this response:</p>
      <div className="space-y-2">
        <StarRow label="Accuracy" field="accuracy" />
        <StarRow label="Helpfulness" field="helpfulness" />
        <StarRow label="Correctness" field="correctness" />
      </div>
      <label className="flex items-center gap-2 mt-3 text-sm text-gray-600">
        <input
          type="checkbox"
          checked={isHallucination}
          onChange={(e) => setIsHallucination(e.target.checked)}
          className="rounded"
        />
        Mark as hallucination / incorrect
      </label>
      <button onClick={handleSubmit} className="btn-primary mt-3 text-sm">
        Submit Rating
      </button>
    </div>
  )
}

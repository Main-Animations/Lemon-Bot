'use client'

import { useState } from 'react'

export default function PowerButton({ status, onToggle }) {
  const [loading, setLoading] = useState(false)

  const handleClick = async () => {
    if (loading) return
    setLoading(true)

    const action = status === 'online' ? 'stop' : 'start'

    try {
      const res = await fetch('/api/bot', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action }),
        signal: AbortSignal.timeout(10000),
      })
      const data = await res.json()

      if (data.status === 'error') {
        alert(data.error || 'Bot management unavailable on this host')
        setLoading(false)
        return
      }

      const statusRes = await fetch('/api/bot/status', { signal: AbortSignal.timeout(5000) })
      const statusData = await statusRes.json()
      onToggle(statusData.status === 'running' ? 'online' : 'offline')
    } catch (err) {
      try {
        const statusRes = await fetch('/api/bot/status', { signal: AbortSignal.timeout(5000) })
        const statusData = await statusRes.json()
        onToggle(statusData.status === 'running' ? 'online' : 'offline')
      } catch {
        onToggle('offline')
      }
    }

    setLoading(false)
  }

  if (status === 'unknown') {
    return (
      <div className="px-6 py-3 rounded-xl font-bold text-white/50" style={{ background: 'rgba(255,255,255,0.1)' }}>
        ⚙️ Local Only
      </div>
    )
  }

  return (
    <button
      onClick={handleClick}
      disabled={loading}
      className="px-6 py-3 rounded-xl font-bold text-white transition-all hover:scale-105 disabled:opacity-50"
      style={{
        background: status === 'online'
          ? 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)'
          : 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)',
        boxShadow: status === 'online' ? '0 4px 15px rgba(239, 68, 68, 0.4)' : '0 4px 15px rgba(34, 197, 94, 0.4)'
      }}
    >
      {loading ? '...' : status === 'online' ? '⏹️ Stop Bot' : '▶️ Start Bot'}
    </button>
  )
}

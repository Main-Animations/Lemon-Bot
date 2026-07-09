'use client'

import { useEffect, useState } from 'react'

export default function StatusCard({ status }) {
  const [pulse, setPulse] = useState(false)

  useEffect(() => {
    const interval = setInterval(() => setPulse(p => !p), 1000)
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="rounded-2xl p-6 mb-6 relative overflow-hidden" style={{
      background: status === 'online'
        ? 'linear-gradient(135deg, #059669 0%, #10b981 50%, #34d399 100%)'
        : 'linear-gradient(135deg, #dc2626 0%, #ef4444 50%, #f87171 100%)',
      boxShadow: status === 'online' ? '0 8px 32px rgba(16, 185, 129, 0.4)' : '0 8px 32px rgba(239, 68, 68, 0.4)'
    }}>
      <div className="absolute inset-0 opacity-10" style={{
        backgroundImage: 'radial-gradient(circle at 20% 50%, white 1px, transparent 1px)',
        backgroundSize: '30px 30px'
      }} />
      <div className="flex items-center gap-5 relative z-10">
        <div className="relative">
          <div className="w-5 h-5 rounded-full" style={{
            background: 'white',
            boxShadow: status === 'online' ? `0 0 ${pulse ? '20px' : '10px'} white` : 'none'
          }} />
          <div className="absolute inset-0 w-5 h-5 rounded-full animate-ping" style={{
            background: 'white',
            opacity: pulse ? 0.3 : 0
          }} />
        </div>
        <div>
          <h2 className="text-2xl font-black text-white tracking-wide">
            {status === 'online' ? '● ONLINE' : '● OFFLINE'}
          </h2>
          <p className="text-white/80 text-sm mt-1">
            {status === 'online' ? 'All systems operational • Last heartbeat: Just now' : 'Bot is currently disconnected'}
          </p>
        </div>
        <div className="ml-auto text-right">
          <p className="text-white/60 text-xs uppercase tracking-widest">System Status</p>
          <p className="text-white font-mono text-lg mt-1">{status === 'online' ? 'HEALTHY' : 'DOWN'}</p>
        </div>
      </div>
    </div>
  )
}

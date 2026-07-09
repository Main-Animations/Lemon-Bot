'use client'

import { useEffect, useState } from 'react'
import StatusCard from '@/components/StatusCard'
import MetricCard from '@/components/MetricCard'
import PowerButton from '@/components/PowerButton'
import CommandStats from '@/components/CommandStats'

export default function Home() {
  const [stats, setStats] = useState(null)
  const [botStatus, setBotStatus] = useState('offline')
  const [time, setTime] = useState(new Date())

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const res = await fetch('/api/stats')
        const data = await res.json()
        setStats(data)
      } catch {}

      try {
        const res = await fetch('/api/bot/status')
        const data = await res.json()
        setBotStatus(data.status === 'running' ? 'online' : 'offline')
      } catch {
        setBotStatus('offline')
      }
    }

    fetchStats()
    const interval = setInterval(fetchStats, 5000)
    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    const timer = setInterval(() => setTime(new Date()), 1000)
    return () => clearInterval(timer)
  }, [])

  const formatUptime = (seconds) => {
    const d = Math.floor(seconds / 86400)
    const h = Math.floor((seconds % 86400) / 3600)
    const m = Math.floor((seconds % 3600) / 60)
    if (d > 0) return `${d}d ${h}h ${m}m`
    if (h > 0) return `${h}h ${m}m`
    return `${m}m`
  }

  const formatTimeSince = (timestamp) => {
    if (!timestamp) return 'Never'
    const diff = Math.floor(Date.now() / 1000) - timestamp
    if (diff < 60) return `${diff}s ago`
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`
    if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`
    return `${Math.floor(diff / 86400)}d ago`
  }

  const latest = stats?.latest
  const avgs = stats?.averages

  return (
    <div className="min-h-screen" style={{ background: 'linear-gradient(135deg, #666600 0%, #556600 30%, #778800 60%, #555500 100%)' }}>
      <div className="max-w-7xl mx-auto p-6 relative z-10">
        {/* Header */}
        <div className="flex items-center justify-between mb-8 p-6 rounded-3xl" style={{
          background: 'linear-gradient(135deg, rgba(250, 204, 21, 0.12) 0%, rgba(34, 197, 94, 0.08) 100%)',
          border: '1px solid rgba(250, 204, 21, 0.2)',
          backdropFilter: 'blur(10px)'
        }}>
          <div className="flex items-center gap-5">
            <div className="relative">
              <img src="/LemonBot.png" alt="LemonBot" className="w-20 h-20 object-contain" />
              <div className="absolute -top-1 -right-1 w-4 h-4 rounded-full" style={{
                background: botStatus === 'online' ? '#22c55e' : '#ef4444',
                boxShadow: botStatus === 'online' ? '0 0 12px #22c55e' : '0 0 12px #ef4444'
              }} />
            </div>
            <div>
              <h1 className="text-5xl font-black tracking-tight" style={{
                color: '#facc15',
                textShadow: '0 0 30px rgba(250, 204, 21, 0.4)'
              }}>LemonBot</h1>
              <p className="text-gray-400 text-lg mt-1 font-light">Dashboard & Control Panel</p>
            </div>
          </div>
          <div className="flex items-center gap-6">
            <div className="text-right">
              <p className="text-xs text-gray-500 uppercase tracking-widest">{time.toLocaleDateString('en-US', { weekday: 'long' })}</p>
              <p className="text-3xl font-mono font-bold" style={{ color: '#22c55e' }}>
                {time.toLocaleTimeString('en-US', { hour12: false })}
              </p>
            </div>
            <PowerButton status={botStatus} onToggle={setBotStatus} />
          </div>
        </div>

        <StatusCard status={botStatus} />

        {/* Last Recorded Stats */}
        <div className="mb-3">
          <h2 className="text-lg font-bold" style={{ color: '#facc15' }}>
            Last Recorded
            {latest && (
              <span className="text-sm font-normal text-gray-500 ml-3">
                Updated {formatTimeSince(latest.last_update)}
              </span>
            )}
          </h2>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3 mb-6">
          <MetricCard title="RAM" value={latest?.ram_mb != null ? `${latest.ram_mb.toFixed(1)} MB` : '—'} icon="💾" color="blue" />
          <MetricCard title="CPU" value={latest?.cpu_percent != null ? `${latest.cpu_percent.toFixed(1)}%` : '—'} icon="⚡" color="green" />
          <MetricCard title="Latency" value={latest?.latency != null ? `${latest.latency.toFixed(0)}ms` : '—'} icon="📡" color="purple" />
          <MetricCard title="Uptime" value={latest?.uptime != null ? formatUptime(latest.uptime) : '—'} icon="⏱️" color="orange" />
          <MetricCard title="Servers" value={latest?.guilds != null ? latest.guilds.toString() : '—'} icon="🏠" color="yellow" />
          <MetricCard title="Users" value={latest?.users != null ? latest.users.toLocaleString() : '—'} icon="👥" color="pink" />
        </div>

        {/* 24h Averages */}
        <div className="mb-3">
          <h2 className="text-lg font-bold" style={{ color: '#facc15' }}>
            24h Averages
            <span className="text-sm font-normal text-gray-500 ml-3">
              {stats?.history_count || 0} snapshots
            </span>
          </h2>
        </div>
        <div className="grid grid-cols-3 gap-3 mb-6">
          <MetricCard title="Avg RAM" value={avgs?.ram_mb != null ? `${avgs.ram_mb} MB` : '—'} icon="💾" color="blue" />
          <MetricCard title="Avg CPU" value={avgs?.cpu_percent != null ? `${avgs.cpu_percent}%` : '—'} icon="⚡" color="green" />
          <MetricCard title="Avg Latency" value={avgs?.latency != null ? `${avgs.latency}ms` : '—'} icon="📡" color="purple" />
        </div>

        {/* Quick Actions */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          <a href="https://discord.com/api/oauth2/authorize?client_id=1495106465512554678&permissions=8&scope=bot" target="_blank" rel="noreferrer" className="group rounded-2xl p-6 text-center transition-all hover:scale-105" style={{ background: 'linear-gradient(135deg, #5865F2 0%, #4752C4 100%)', boxShadow: '0 8px 24px rgba(88, 101, 242, 0.4)' }}>
            <div className="text-4xl mb-3">➕</div>
            <p className="text-white font-black text-lg">Invite Bot</p>
            <p className="text-white/60 text-sm mt-1">Add to your server</p>
          </a>
          <a href="https://top.gg/bot/1495106465512554678" target="_blank" rel="noreferrer" className="group rounded-2xl p-6 text-center transition-all hover:scale-105" style={{ background: 'linear-gradient(135deg, #facc15 0%, #eab308 100%)', boxShadow: '0 8px 24px rgba(250, 204, 21, 0.4)' }}>
            <div className="text-4xl mb-3">🗳️</div>
            <p className="text-gray-900 font-black text-lg">Vote</p>
            <p className="text-gray-700 text-sm mt-1">Support on Top.gg</p>
          </a>
          <a href="https://discord.com/invite/y323db5UQG" target="_blank" rel="noreferrer" className="group rounded-2xl p-6 text-center transition-all hover:scale-105" style={{ background: 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)', boxShadow: '0 8px 24px rgba(34, 197, 94, 0.4)' }}>
            <div className="text-4xl mb-3">💬</div>
            <p className="text-white font-black text-lg">Support</p>
            <p className="text-white/60 text-sm mt-1">Join Discord server</p>
          </a>
        </div>

        <CommandStats />

        {/* Footer */}
        <div className="mt-6 rounded-2xl p-5" style={{ background: 'rgba(255, 255, 255, 0.02)', border: '1px solid rgba(255, 255, 255, 0.06)' }}>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4 text-center">
            <div>
              <p className="text-gray-500 text-xs uppercase tracking-widest">Bot ID</p>
              <p className="font-mono text-xs mt-1" style={{ color: '#facc15' }}>1495106465512554678</p>
            </div>
            <div>
              <p className="text-gray-500 text-xs uppercase tracking-widest">Prefix</p>
              <p className="font-black text-lg mt-1" style={{ color: '#22c55e' }}>L!</p>
            </div>
            <div>
              <p className="text-gray-500 text-xs uppercase tracking-widest">Commands</p>
              <p className="font-black text-lg mt-1" style={{ color: '#a855f7' }}>100+</p>
            </div>
            <div>
              <p className="text-gray-500 text-xs uppercase tracking-widest">Categories</p>
              <p className="font-black text-lg mt-1" style={{ color: '#3b82f6' }}>20</p>
            </div>
            <div>
              <p className="text-gray-500 text-xs uppercase tracking-widest">Version</p>
              <p className="font-black text-lg mt-1" style={{ color: '#f97316' }}>1.0.0</p>
            </div>
          </div>
        </div>

        {/* Legal Footer */}
        <div className="mt-4 rounded-2xl p-5 text-center" style={{ background: 'rgba(255, 255, 255, 0.02)', border: '1px solid rgba(255, 255, 255, 0.06)' }}>
          <p className="text-sm" style={{ color: '#000000' }}>
            &copy; 2025-2026 <span className="font-bold" style={{ color: '#facc15' }}>Lemon Company LLC</span>. All rights reserved.
          </p>
          <div className="flex justify-center gap-6 mt-2">
            <a href="https://github.com/kindernuchos/LemonBot-ToS/blob/main/README.md" target="_blank" rel="noreferrer" className="text-xs hover:underline" style={{ color: '#facc15' }}>
              Terms of Service
            </a>
            <a href="https://github.com/kindernuchos/LemonBot-Privacy-Police/blob/main/README.md" target="_blank" rel="noreferrer" className="text-xs hover:underline" style={{ color: '#22c55e' }}>
              Privacy Policy
            </a>
          </div>
        </div>
      </div>
    </div>
  )
}

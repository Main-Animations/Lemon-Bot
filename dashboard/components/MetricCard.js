'use client'

const colorMap = {
  blue: { bg: 'linear-gradient(135deg, #2563eb 0%, #3b82f6 50%, #60a5fa 100%)', shadow: 'rgba(59, 130, 246, 0.35)' },
  green: { bg: 'linear-gradient(135deg, #16a34a 0%, #22c55e 50%, #4ade80 100%)', shadow: 'rgba(34, 197, 94, 0.35)' },
  purple: { bg: 'linear-gradient(135deg, #9333ea 0%, #a855f7 50%, #c084fc 100%)', shadow: 'rgba(168, 85, 247, 0.35)' },
  orange: { bg: 'linear-gradient(135deg, #ea580c 0%, #f97316 50%, #fb923c 100%)', shadow: 'rgba(249, 115, 22, 0.35)' },
  yellow: { bg: 'linear-gradient(135deg, #ca8a04 0%, #eab308 50%, #facc15 100%)', shadow: 'rgba(250, 204, 21, 0.35)' },
  pink: { bg: 'linear-gradient(135deg, #db2777 0%, #ec4899 50%, #f472b6 100%)', shadow: 'rgba(236, 72, 153, 0.35)' },
}

export default function MetricCard({ title, value, icon, color }) {
  const c = colorMap[color] || colorMap.blue
  return (
    <div className="rounded-2xl p-5 text-white relative overflow-hidden transition hover:scale-105" style={{
      background: c.bg,
      boxShadow: `0 8px 24px ${c.shadow}`
    }}>
      <div className="absolute inset-0 opacity-10" style={{
        backgroundImage: 'radial-gradient(circle at 80% 20%, white 1px, transparent 1px)',
        backgroundSize: '20px 20px'
      }} />
      <div className="flex items-center gap-3 relative z-10">
        <span className="text-3xl">{icon}</span>
        <div>
          <p className="text-xs uppercase tracking-widest opacity-80">{title}</p>
          <p className="text-xl font-black mt-0.5">{value}</p>
        </div>
      </div>
    </div>
  )
}

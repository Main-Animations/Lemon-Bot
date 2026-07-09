'use client'

export default function CommandStats() {
  const categories = [
    { name: 'Economy', commands: 12, icon: '💰', color: '#facc15' },
    { name: 'Earning', commands: 8, icon: '⛏️', color: '#22c55e' },
    { name: 'Casino', commands: 10, icon: '🎰', color: '#a855f7' },
    { name: 'Crime', commands: 11, icon: '🕵️', color: '#ef4444' },
    { name: 'Jobs', commands: 4, icon: '💼', color: '#3b82f6' },
    { name: 'Castles', commands: 15, icon: '🏰', color: '#f97316' },
    { name: 'Gangs', commands: 12, icon: '⚔️', color: '#6b7280' },
    { name: 'Social', commands: 10, icon: '📱', color: '#ec4899' },
    { name: 'PC & Tech', commands: 10, icon: '💻', color: '#06b6d4' },
    { name: 'Pets', commands: 7, icon: '🐾', color: '#eab308' },
  ]

  return (
    <div className="rounded-2xl p-6" style={{ background: 'rgba(255, 255, 255, 0.03)', border: '1px solid rgba(255, 255, 255, 0.08)' }}>
      <div className="flex items-center justify-between mb-5">
        <h2 className="text-xl font-black" style={{ color: '#facc15' }}>Command Categories</h2>
        <span className="text-sm text-gray-400">100+ commands total</span>
      </div>
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        {categories.map((cat) => (
          <div key={cat.name} className="rounded-xl p-4 text-center transition hover:scale-105" style={{ background: `${cat.color}10`, border: `1px solid ${cat.color}30` }}>
            <span className="text-3xl block mb-2">{cat.icon}</span>
            <p className="font-bold text-white text-sm">{cat.name}</p>
            <p className="text-xs mt-1" style={{ color: cat.color }}>{cat.commands} cmds</p>
          </div>
        ))}
      </div>
    </div>
  )
}

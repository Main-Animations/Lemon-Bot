import { NextResponse } from 'next/server'
import { MongoClient } from 'mongodb'

const MONGO_URI = 'mongodb://LemonBot:MGLFp6AjjLZOuLsn@ac-azkvtam-shard-00-00.sgradp3.mongodb.net:27017,ac-azkvtam-shard-00-01.sgradp3.mongodb.net:27017,ac-azkvtam-shard-00-02.sgradp3.mongodb.net:27017/lemonbot?ssl=true&authSource=admin&retryWrites=true&w=majority'

let cachedClient = null
let cachedDb = null
let lastConnected = null

async function connectToDatabase() {
  // If we have a cached client, check if it's still alive
  if (cachedClient && cachedDb) {
    try {
      await cachedClient.db('admin').command({ ping: 1 })
      return { client: cachedClient, db: cachedDb }
    } catch {
      // Connection is dead, reset cache
      cachedClient = null
      cachedDb = null
    }
  }

  try {
    const client = await MongoClient.connect(MONGO_URI, {
      serverSelectionTimeoutMS: 10000,
      connectTimeoutMS: 10000,
      socketTimeoutMS: 10000,
      maxPoolSize: 5,
      minPoolSize: 1,
    })

    const db = client.db('lemonbot')
    cachedClient = client
    cachedDb = db
    lastConnected = new Date().toISOString()

    return { client, db }
  } catch (error) {
    console.error('MongoDB connection error:', error.message)
    cachedClient = null
    cachedDb = null
    throw error
  }
}

export const dynamic = 'force-dynamic'

export async function GET() {
  try {
    const { db } = await connectToDatabase()

    const latest = await db.collection('bot_metrics').findOne({ _id: 'main' })

    const dayAgo = Math.floor(Date.now() / 1000) - 86400
    const history = await db.collection('bot_metrics_history')
      .find({ timestamp: { $gte: dayAgo } })
      .sort({ timestamp: -1 })
      .limit(100)
      .toArray()

    let avgRam = 0, avgCpu = 0, avgLatency = 0
    if (history.length > 0) {
      avgRam = history.reduce((sum, h) => sum + (h.ram_mb || 0), 0) / history.length
      avgCpu = history.reduce((sum, h) => sum + (h.cpu_percent || 0), 0) / history.length
      avgLatency = history.reduce((sum, h) => sum + (h.latency || 0), 0) / history.length
    }

    const now = Math.floor(Date.now() / 1000)
    const stale = !latest || (now - (latest.last_update || 0)) > 120

    return NextResponse.json({
      latest: latest ? {
        ram_mb: latest.ram_mb || 0,
        cpu_percent: latest.cpu_percent || 0,
        uptime: latest.uptime || 0,
        guilds: latest.guilds || 0,
        users: latest.users || 0,
        latency: latest.latency || 0,
        last_update: latest.last_update || 0,
      } : null,
      averages: {
        ram_mb: Math.round(avgRam * 10) / 10,
        cpu_percent: Math.round(avgCpu * 10) / 10,
        latency: Math.round(avgLatency),
      },
      history_count: history.length,
      status: stale ? 'offline' : 'online',
      db_connected: true,
      last_connected: lastConnected,
    })
  } catch (error) {
    console.error('Stats error:', error.message)
    cachedClient = null
    cachedDb = null
    return NextResponse.json({
      latest: null,
      averages: { ram_mb: 0, cpu_percent: 0, latency: 0 },
      history_count: 0,
      status: 'offline',
      db_connected: false,
      last_connected: lastConnected,
    })
  }
}

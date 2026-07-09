import { NextResponse } from 'next/server'

export const dynamic = 'force-dynamic'

export async function POST() {
  return NextResponse.json({
    status: 'error',
    error: 'Bot management is only available when running locally. Use the terminal to start/stop the bot.'
  }, { status: 503 })
}

export async function GET() {
  return NextResponse.json({ status: 'unknown' })
}

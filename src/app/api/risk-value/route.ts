import { createClient } from '@/utils/supabase/server'
import { NextResponse } from 'next/server'

export async function GET(request: Request) {
  const { searchParams } = new URL(request.url)
  const severity = searchParams.get('severity')
  const probability = searchParams.get('probability')

  if (!severity || !probability) {
    return NextResponse.json({ error: 'Missing parameters' }, { status: 400 })
  }

  const supabase = await createClient()

  const { data, error } = await supabase
    .from('risk_matrix')
    .select('risk_value')
    .eq('severity', parseInt(severity))
    .eq('probability', parseInt(probability))
    .single()

  if (error) {
    const fallback = Math.min(7, Math.max(1, Math.round((parseInt(severity) + parseInt(probability)) / 2)))
    return NextResponse.json({ risk_value: fallback, fallback: true })
  }

  return NextResponse.json({ risk_value: data.risk_value })
}

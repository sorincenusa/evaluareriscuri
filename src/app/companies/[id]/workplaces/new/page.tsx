'use client'

import { useState, use } from 'react'
import { createClient } from '@/utils/supabase/client'
import { useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from '@/components/ui/card'

export default function NewWorkplacePage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params)
  const router = useRouter()
  const [loading, setLoading] = useState(false)
  const [title, setTitle] = useState('')
  const [location, setLocation] = useState('')
  const [sector, setSector] = useState('')

  const supabase = createClient()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)

    const { error } = await supabase.from('workplaces').insert({
      company_id: id,
      title,
      location,
      sector,
    })

    if (!error) {
      router.push(`/companies/${id}`)
      router.refresh()
    }
    setLoading(false)
  }

  return (
    <div className="container mx-auto py-10 px-4 max-w-2xl">
      <Card>
        <CardHeader>
          <CardTitle>Adaugă Post de Lucru Nou</CardTitle>
        </CardHeader>
        <form onSubmit={handleSubmit}>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="title">Denumire Post</Label>
              <Input id="title" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Ex: Sudor, Operator CNC..." required />
            </div>
            <div className="space-y-2">
              <Label htmlFor="location">Locație / Punct Lucru</Label>
              <Input id="location" value={location} onChange={(e) => setLocation(e.target.value)} />
            </div>
            <div className="space-y-2">
              <Label htmlFor="sector">Sector / Departament</Label>
              <Input id="sector" value={sector} onChange={(e) => setSector(e.target.value)} />
            </div>
          </CardContent>
          <CardFooter className="flex justify-between">
            <Button variant="ghost" type="button" onClick={() => router.back()}>Anulează</Button>
            <Button type="submit" disabled={loading}>{loading ? 'Se salvează...' : 'Salvează Postul'}</Button>
          </CardFooter>
        </form>
      </Card>
    </div>
  )
}

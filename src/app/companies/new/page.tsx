'use client'

import { useState, use } from 'react'
import { createClient } from '@/utils/supabase/client'
import { useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from '@/components/ui/card'
import { Textarea } from "@/components/ui/textarea"

export default function NewCompanyPage() {
  const router = useRouter()
  const [loading, setLoading] = useState(false)
  const [name, setName] = useState('')
  const [cui, setCui] = useState('')
  const [address, setAddress] = useState('')
  const [description, setDescription] = useState('')

  const supabase = createClient()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)

    const { data: { user } } = await supabase.auth.getUser()

    const { error } = await supabase.from('companies').insert({
      name,
      cui,
      address,
      description,
      created_by: user?.id
    })

    if (!error) {
      router.push('/')
      router.refresh()
    }
    setLoading(false)
  }

  return (
    <div className="container mx-auto py-10 px-4 max-w-2xl">
      <Card>
        <CardHeader>
          <CardTitle>Adaugă Companie Nouă</CardTitle>
        </CardHeader>
        <form onSubmit={handleSubmit}>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="name">Denumire Societate</Label>
              <Input id="name" value={name} onChange={(e) => setName(e.target.value)} required />
            </div>
            <div className="space-y-2">
              <Label htmlFor="cui">CUI</Label>
              <Input id="cui" value={cui} onChange={(e) => setCui(e.target.value)} />
            </div>
            <div className="space-y-2">
              <Label htmlFor="address">Adresă Sediu</Label>
              <Textarea id="address" value={address} onChange={(e) => setAddress(e.target.value)} />
            </div>
            <div className="space-y-2">
              <Label htmlFor="description">Descriere Activitate</Label>
              <Textarea id="description" value={description} onChange={(e) => setDescription(e.target.value)} />
            </div>
          </CardContent>
          <CardFooter className="flex justify-between">
            <Button variant="ghost" type="button" onClick={() => router.back()}>Anulează</Button>
            <Button type="submit" disabled={loading}>{loading ? 'Se salvează...' : 'Salvează Compania'}</Button>
          </CardFooter>
        </form>
      </Card>
    </div>
  )
}

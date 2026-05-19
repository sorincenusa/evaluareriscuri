'use client'

import { useState, useEffect, use, useMemo } from 'react'
import { createClient } from '@/utils/supabase/client'
import { useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from '@/components/ui/card'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Textarea } from "@/components/ui/textarea"
import { RiskComponent, RiskType } from '@/lib/types'

export default function NewRiskFactorPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params)
  const router = useRouter()
  const [loading, setLoading] = useState(false)
  const [components, setComponents] = useState<RiskComponent[]>([])
  const [riskTypes, setRiskTypes] = useState<RiskType[]>([])
  const [selectedComponent, setSelectedComponent] = useState('')
  const [selectedRiskType, setSelectedRiskType] = useState('')
  const [description, setDescription] = useState('')
  const [severity, setSeverity] = useState(3)
  const [probability, setProbability] = useState(3)
  const [riskValue, setRiskValue] = useState(3)

  const supabase = useMemo(() => createClient(), [])

  useEffect(() => {
    async function fetchData() {
      const { data: comps } = await supabase.from('risk_components').select('*').order('order')
      if (comps) setComponents(comps as RiskComponent[])
    }
    fetchData()
  }, [supabase])

  useEffect(() => {
    if (selectedComponent) {
      async function fetchTypes() {
        const { data: types } = await supabase
          .from('risk_types')
          .select('*')
          .eq('component_id', selectedComponent)
        if (types) setRiskTypes(types as RiskType[])
      }
      fetchTypes()
    }
  }, [selectedComponent, supabase])

  useEffect(() => {
    async function updateRiskValue() {
      const res = await fetch(`/api/risk-value?severity=${severity}&probability=${probability}`)
      const data = await res.json()
      setRiskValue(data.risk_value)
    }
    updateRiskValue()
  }, [severity, probability])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)

    const { error } = await supabase.from('risk_factors').insert({
      workplace_id: id,
      component_id: selectedComponent,
      risk_type_id: selectedRiskType,
      description,
      severity,
      probability,
      risk_value: riskValue
    })

    if (!error) {
      router.push(`/workplaces/${id}`)
      router.refresh()
    }
    setLoading(false)
  }

  return (
    <div className="container mx-auto py-10 px-4 max-w-2xl">
      <Card>
        <CardHeader>
          <CardTitle>Adaugă Factor de Risc</CardTitle>
        </CardHeader>
        <form onSubmit={handleSubmit}>
          <CardContent className="space-y-6">
            <div className="space-y-2">
              <Label>Componenta sistemului de muncă</Label>
              <Select onValueChange={setSelectedComponent} required>
                <SelectTrigger>
                  <SelectValue placeholder="Selectează componenta" />
                </SelectTrigger>
                <SelectContent>
                  {components.map((c) => (
                    <SelectItem key={c.id} value={c.id}>{c.name}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {selectedComponent && (
              <div className="space-y-2">
                <Label>Tip de risc</Label>
                <Select onValueChange={setSelectedRiskType} required>
                  <SelectTrigger>
                    <SelectValue placeholder="Selectează tipul" />
                  </SelectTrigger>
                  <SelectContent>
                    {riskTypes.map((t) => (
                      <SelectItem key={t.id} value={t.id}>{t.name}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            )}

            <div className="space-y-2">
              <Label>Descriere factor de risc</Label>
              <Textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Ex: Electrocutare prin atingere directă..."
                required
              />
            </div>

            <div className="grid grid-cols-2 gap-8">
              <div className="space-y-4">
                <Label>Gravitate (G): {severity}</Label>
                <div className="flex gap-1">
                  {[1, 2, 3, 4, 5, 6, 7].map((val) => (
                    <Button
                      key={val}
                      type="button"
                      variant={severity === val ? "default" : "outline"}
                      className="flex-1 px-0"
                      onClick={() => setSeverity(val)}
                    >
                      {val}
                    </Button>
                  ))}
                </div>
              </div>
              <div className="space-y-4">
                <Label>Probabilitate (P): {probability}</Label>
                <div className="flex gap-1">
                  {[1, 2, 3, 4, 5, 6, 7].map((val) => (
                    <Button
                      key={val}
                      type="button"
                      variant={probability === val ? "default" : "outline"}
                      className="flex-1 px-0"
                      onClick={() => setProbability(val)}
                    >
                      {val}
                    </Button>
                  ))}
                </div>
              </div>
            </div>

            <div className="p-4 bg-muted rounded-lg flex justify-between items-center">
              <span className="font-semibold">Nivel de Risc (R):</span>
              <span className={`text-2xl font-bold px-4 py-1 rounded-full text-white
                ${riskValue >= 5 ? 'bg-red-500' : riskValue >= 3 ? 'bg-orange-500' : 'bg-green-500'}`}>
                {riskValue}
              </span>
            </div>
          </CardContent>
          <CardFooter className="flex justify-between">
            <Button variant="ghost" type="button" onClick={() => router.back()}>Anulează</Button>
            <Button type="submit" disabled={loading}>{loading ? 'Se salvează...' : 'Salvează Factor'}</Button>
          </CardFooter>
        </form>
      </Card>
    </div>
  )
}

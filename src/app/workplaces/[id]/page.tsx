import { createClient } from '@/utils/supabase/server'
import { redirect } from 'next/navigation'
import Link from 'next/link'
import { Button } from '@/components/ui/button'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { calculateNGR, interpretRiskLevel } from '@/lib/risk-calculations'
import { PlusCircle, ArrowLeft } from 'lucide-react'
import PDFClientWrapper from '@/components/pdf/client-wrapper'
import { Workplace, RiskFactor } from '@/lib/types'

export default async function WorkplacePage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params
  const supabase = await createClient()

  const { data, error } = await supabase
    .from('workplaces')
    .select(`
      *,
      company:companies(*),
      risk_factors(
        *,
        component:risk_components(name),
        risk_type:risk_types(name)
      )
    `)
    .eq('id', id)
    .single()

  if (!data || error) {
    return redirect('/')
  }

  const workplace = data as Workplace & {
    company: { name: string },
    risk_factors: (RiskFactor & { component: { name: string }, risk_type: { name: string } })[]
  }

  const riskValues = workplace.risk_factors.map((f) => f.risk_value)
  const ngr = calculateNGR(riskValues)

  return (
    <div className="container mx-auto py-10 px-4">
      <div className="mb-6">
        <Button variant="ghost" asChild className="mb-4">
          <Link href={`/companies/${workplace.company_id}`}>
            <ArrowLeft className="mr-2 h-4 w-4" /> Înapoi la {workplace.company.name}
          </Link>
        </Button>
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-3xl font-bold tracking-tight">{workplace.title}</h1>
            <p className="text-muted-foreground">{workplace.location} | {workplace.sector}</p>
          </div>
          <div className="flex gap-2">
             <PDFClientWrapper
               workplace={workplace}
               ngr={ngr}
               riskFactors={workplace.risk_factors}
             />
             <Button asChild>
                <Link href={`/workplaces/${id}/risks/new`}>
                  <PlusCircle className="mr-2 h-4 w-4" /> Factor de risc
                </Link>
             </Button>
          </div>
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-3 mb-8">
        <Card className="md:col-span-2">
            <CardHeader>
                <CardTitle>Nivel Global de Risc (NGR)</CardTitle>
            </CardHeader>
            <CardContent className="flex items-center gap-8">
                <div className="text-6xl font-bold text-primary">{ngr}</div>
                <div>
                    <p className="text-lg font-medium">{interpretRiskLevel(ngr)}</p>
                    <p className="text-sm text-muted-foreground">Calculat pe baza a {workplace.risk_factors.length} factori de risc identificati.</p>
                </div>
            </CardContent>
        </Card>
      </div>

      <Tabs defaultValue="factors" className="w-full">
        <TabsList className="grid w-full grid-cols-2 lg:w-[400px]">
          <TabsTrigger value="factors">Factori de Risc</TabsTrigger>
          <TabsTrigger value="details">Descriere Post</TabsTrigger>
        </TabsList>
        <TabsContent value="factors" className="mt-6">
          <Card>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead className="w-[80px]">F</TableHead>
                  <TableHead>Componentă / Factor de Risc</TableHead>
                  <TableHead className="text-center">G</TableHead>
                  <TableHead className="text-center">P</TableHead>
                  <TableHead className="text-center">R</TableHead>
                  <TableHead className="text-right">Acțiuni</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {workplace.risk_factors.map((factor) => (
                  <TableRow key={factor.id}>
                    <TableCell className="font-medium">F{factor.order_index}</TableCell>
                    <TableCell>
                      <div className="font-semibold text-xs text-muted-foreground uppercase">{factor.component?.name}</div>
                      <div className="mt-1">{factor.description}</div>
                    </TableCell>
                    <TableCell className="text-center">{factor.severity}</TableCell>
                    <TableCell className="text-center">{factor.probability}</TableCell>
                    <TableCell className="text-center">
                      <span className={`inline-flex items-center justify-center w-8 h-8 rounded-full font-bold text-white
                        ${factor.risk_value >= 5 ? 'bg-red-500' : factor.risk_value >= 3 ? 'bg-orange-500' : 'bg-green-500'}`}>
                        {factor.risk_value}
                      </span>
                    </TableCell>
                    <TableCell className="text-right">
                      <Button variant="ghost" size="sm">Edit</Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </Card>
        </TabsContent>
        <TabsContent value="details">
            <div className="grid gap-6 md:grid-cols-2">
                <Card>
                    <CardHeader><CardTitle className="text-sm font-semibold uppercase">Mijloace de producție</CardTitle></CardHeader>
                    <CardContent className="text-sm">{workplace.equipment_description || 'Nespecificat'}</CardContent>
                </Card>
                <Card>
                    <CardHeader><CardTitle className="text-sm font-semibold uppercase">Mediul de muncă</CardTitle></CardHeader>
                    <CardContent className="text-sm">{workplace.environment_description || 'Nespecificat'}</CardContent>
                </Card>
            </div>
        </TabsContent>
      </Tabs>
    </div>
  )
}

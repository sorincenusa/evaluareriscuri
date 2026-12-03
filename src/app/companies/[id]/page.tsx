import { createClient } from '@/utils/supabase/server'
import { redirect } from 'next/navigation'
import Link from 'next/link'
import { Button } from '@/components/ui/button'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card'
import { PlusCircle, ArrowLeft, Briefcase, Users } from 'lucide-react'
import { Company, Workplace } from '@/lib/types'

export default async function CompanyDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params
  const supabase = await createClient()

  const { data, error } = await supabase
    .from('companies')
    .select('*, workplaces(*)')
    .eq('id', id)
    .single()

  if (!data || error) {
    return redirect('/')
  }

  const company = data as Company & { workplaces: Workplace[] }

  return (
    <div className="container mx-auto py-10 px-4">
      <div className="mb-8">
        <Button variant="ghost" asChild className="mb-4">
          <Link href="/">
            <ArrowLeft className="mr-2 h-4 w-4" /> Înapoi la Dashboard
          </Link>
        </Button>
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-3xl font-bold tracking-tight">{company.name}</h1>
            <p className="text-muted-foreground">CUI: {company.cui || 'N/A'}</p>
          </div>
          <Button asChild>
            <Link href={`/companies/${id}/workplaces/new`}>
              <PlusCircle className="mr-2 h-4 w-4" /> Adaugă Post Lucru
            </Link>
          </Button>
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-3">
        <Card className="md:col-span-1">
          <CardHeader><CardTitle>Detalii Companie</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div>
              <p className="text-sm font-medium text-muted-foreground">Adresă</p>
              <p>{company.address || 'Nespecificată'}</p>
            </div>
            <div>
              <p className="text-sm font-medium text-muted-foreground">Activitate</p>
              <p>{company.description || 'Nespecificată'}</p>
            </div>
          </CardContent>
        </Card>

        <div className="md:col-span-2 space-y-4">
          <h2 className="text-xl font-semibold flex items-center">
            <Briefcase className="mr-2 h-5 w-5" /> Posturi de Lucru
          </h2>
          <div className="grid gap-4">
            {company.workplaces?.map((wp: Workplace) => (
              <Card key={wp.id} className="hover:shadow-md transition-shadow">
                <CardContent className="p-6 flex justify-between items-center">
                  <div>
                    <h3 className="font-bold text-lg">{wp.title}</h3>
                    <p className="text-sm text-muted-foreground">{wp.location || wp.sector}</p>
                    <div className="flex items-center mt-2 text-xs text-muted-foreground">
                        <Users className="mr-1 h-3 w-3" /> {wp.workers_count} lucrători
                    </div>
                  </div>
                  <Button asChild variant="outline">
                    <Link href={`/workplaces/${wp.id}`}>Evaluare</Link>
                  </Button>
                </CardContent>
              </Card>
            ))}
            {company.workplaces?.length === 0 && (
              <div className="py-12 text-center border-2 border-dashed rounded-lg">
                <p className="text-muted-foreground">Nu există posturi de lucru adăugate.</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

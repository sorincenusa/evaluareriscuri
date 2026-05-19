import { createClient } from '@/utils/supabase/server'
import { redirect } from 'next/navigation'
import Link from 'next/link'
import { Button } from '@/components/ui/button'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card'
import { PlusCircle, Building2, Briefcase } from 'lucide-react'

export default async function DashboardPage() {
  const supabase = await createClient()

  const {
    data: { user },
  } = await supabase.auth.getUser()

  if (!user) {
    return redirect('/login')
  }

  const { data: companies } = await supabase
    .from('companies')
    .select('*, workplaces(id, risk_factors(risk_value))')
    .eq('created_by', user.id)

  return (
    <div className="container mx-auto py-10 px-4">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold tracking-tight">Dashboard Evaluare Riscuri</h1>
        <Button asChild>
          <Link href="/companies/new">
            <PlusCircle className="mr-2 h-4 w-4" /> Adaugă Companie
          </Link>
        </Button>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4 mb-8">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Companii</CardTitle>
            <Building2 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{companies?.length || 0}</div>
          </CardContent>
        </Card>
      </div>

      <h2 className="text-xl font-semibold mb-4">Companii Recente</h2>
      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {companies?.map((company) => (
          <Card key={company.id} className="hover:shadow-lg transition-shadow">
            <CardHeader>
              <CardTitle className="flex justify-between items-start">
                <span>{company.name}</span>
                <span className="text-xs font-normal text-muted-foreground">{company.cui}</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2 text-sm">
                <div className="flex items-center text-muted-foreground">
                  <Briefcase className="mr-2 h-4 w-4" />
                  {company.workplaces?.length || 0} Posturi de lucru
                </div>
              </div>
            </CardContent>
            <CardContent className="pt-0 flex gap-2">
              <Button variant="outline" size="sm" asChild className="w-full">
                <Link href={`/companies/${company.id}`}>Detalii</Link>
              </Button>
            </CardContent>
          </Card>
        ))}
        {companies?.length === 0 && (
          <div className="col-span-full py-12 text-center border-2 border-dashed rounded-lg">
            <p className="text-muted-foreground">Nu există companii adăugate.</p>
            <Button variant="link" asChild>
              <Link href="/companies/new">Creează prima companie</Link>
            </Button>
          </div>
        )}
      </div>
    </div>
  )
}

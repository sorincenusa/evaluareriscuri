'use client';

import { PDFDownloadLink } from '@react-pdf/renderer';
import { WorkplaceReport } from './workplace-report';
import { Button } from '@/components/ui/button';
import { FileDown } from 'lucide-react';

export default function PDFDownloadButton({ workplace, ngr, riskFactors }: any) {
  return (
    <PDFDownloadLink
      document={<WorkplaceReport workplace={workplace} ngr={ngr} riskFactors={riskFactors} />}
      fileName={`raport-ssm-${workplace.title.toLowerCase().replace(/ /g, '-')}.pdf`}
    >
      {({ loading }) => (
        <Button variant="outline" disabled={loading}>
          <FileDown className="mr-2 h-4 w-4" />
          {loading ? 'Se generează...' : 'Descarcă PDF'}
        </Button>
      )}
    </PDFDownloadLink>
  );
}

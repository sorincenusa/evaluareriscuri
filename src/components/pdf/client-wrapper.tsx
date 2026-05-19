'use client';

import dynamic from 'next/dynamic'
import { Workplace, RiskFactor } from '@/lib/types';

interface PDFClientWrapperProps {
  workplace: Workplace & { company: { name: string } };
  ngr: number;
  riskFactors: RiskFactor[];
}

const PDFDownloadButton = dynamic(() => import('@/components/pdf/download-button'), {
  ssr: false,
})

export default function PDFClientWrapper(props: PDFClientWrapperProps) {
  return <PDFDownloadButton {...props} />
}

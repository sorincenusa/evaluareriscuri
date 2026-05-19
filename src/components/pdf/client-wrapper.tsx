'use client';

import dynamic from 'next/dynamic'

const PDFDownloadButton = dynamic(() => import('@/components/pdf/download-button'), {
  ssr: false,
})

export default function PDFClientWrapper(props: any) {
  return <PDFDownloadButton {...props} />
}

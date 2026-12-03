import { Document, Page, Text, View, StyleSheet } from '@react-pdf/renderer';
import { Workplace, RiskFactor } from '@/lib/types';

const styles = StyleSheet.create({
  page: {
    padding: 40,
    fontSize: 10,
    fontFamily: 'Helvetica',
  },
  title: {
    fontSize: 18,
    textAlign: 'center',
    marginBottom: 20,
    textTransform: 'uppercase',
    fontWeight: 'bold',
  },
  section: {
    marginBottom: 10,
  },
  table: {
    display: 'flex',
    width: 'auto',
    borderStyle: 'solid',
    borderWidth: 1,
    borderRightWidth: 0,
    borderBottomWidth: 0,
  },
  tableRow: {
    margin: 'auto',
    flexDirection: 'row',
  },
  tableColHeader: {
    width: '15%',
    borderStyle: 'solid',
    borderWidth: 1,
    borderLeftWidth: 0,
    borderTopWidth: 0,
    backgroundColor: '#eeeeee',
    padding: 5,
    fontWeight: 'bold',
  },
  tableCol: {
    width: '15%',
    borderStyle: 'solid',
    borderWidth: 1,
    borderLeftWidth: 0,
    borderTopWidth: 0,
    padding: 5,
  },
  descCol: {
    width: '55%',
    borderStyle: 'solid',
    borderWidth: 1,
    borderLeftWidth: 0,
    borderTopWidth: 0,
    padding: 5,
  },
  ngrContainer: {
    marginTop: 20,
    padding: 10,
    borderWidth: 2,
    borderColor: '#333',
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  }
});

interface WorkplaceReportProps {
  workplace: Workplace & { company?: { name: string } };
  ngr: number;
  riskFactors: RiskFactor[];
}

export const WorkplaceReport = ({ workplace, ngr, riskFactors }: WorkplaceReportProps) => (
  <Document>
    <Page size="A4" style={styles.page}>
      <Text style={styles.title}>FIȘA DE EVALUARE A LOCULUI DE MUNCĂ</Text>

      <View style={styles.section}>
        <Text>Unitatea: {workplace.company?.name}</Text>
        <Text>Loc de muncă: {workplace.title}</Text>
      </View>

      <View style={styles.table}>
        <View style={styles.tableRow}>
          <View style={[styles.tableColHeader, { width: '5%' }]}><Text>Nr.</Text></View>
          <View style={styles.descCol}><Text>Factor de risc identificat</Text></View>
          <View style={[styles.tableColHeader, { width: '10%' }]}><Text>G</Text></View>
          <View style={[styles.tableColHeader, { width: '10%' }]}><Text>P</Text></View>
          <View style={[styles.tableColHeader, { width: '10%' }]}><Text>R</Text></View>
        </View>
        {riskFactors.map((f: RiskFactor, index: number) => (
          <View key={f.id} style={styles.tableRow}>
            <View style={[styles.tableCol, { width: '5%' }]}><Text>{index + 1}</Text></View>
            <View style={styles.descCol}><Text>{f.description}</Text></View>
            <View style={[styles.tableCol, { width: '10%' }]}><Text>{f.severity}</Text></View>
            <View style={[styles.tableCol, { width: '10%' }]}><Text>{f.probability}</Text></View>
            <View style={[styles.tableCol, { width: '10%' }]}><Text>{f.risk_value}</Text></View>
          </View>
        ))}
      </View>

      <View style={styles.ngrContainer}>
        <Text style={{ fontWeight: 'bold' }}>NIVEL GLOBAL DE RISC (NGR):</Text>
        <Text style={{ fontSize: 24, fontWeight: 'bold' }}>{ngr}</Text>
      </View>
    </Page>
  </Document>
);

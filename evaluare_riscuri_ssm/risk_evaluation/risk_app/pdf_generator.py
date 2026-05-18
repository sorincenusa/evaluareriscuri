"""
Generator de rapoarte PDF pentru Evaluarea Riscurilor SSM
Conform metodologiei INCDPM București
"""
from io import BytesIO
from datetime import datetime
from django.template.loader import render_to_string
from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration

# CSS pentru raport
REPORT_CSS = """
@page {
    size: A4;
    margin: 2cm 1.5cm;
    @top-center {
        content: "Evaluarea Riscurilor - " string(company-name);
        font-size: 9pt;
        color: #666;
    }
    @bottom-center {
        content: counter(page) " / " counter(pages);
        font-size: 9pt;
    }
}

body {
    font-family: 'DejaVu Sans', Arial, sans-serif;
    font-size: 11pt;
    line-height: 1.4;
    color: #333;
}

h1 {
    font-size: 18pt;
    color: #1a365d;
    text-align: center;
    margin-bottom: 20pt;
    page-break-after: avoid;
}

h2 {
    font-size: 14pt;
    color: #2c5282;
    border-bottom: 2px solid #2c5282;
    padding-bottom: 5pt;
    margin-top: 20pt;
    page-break-after: avoid;
}

h3 {
    font-size: 12pt;
    color: #2d3748;
    margin-top: 15pt;
    page-break-after: avoid;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin: 10pt 0;
    font-size: 9pt;
}

th, td {
    border: 1px solid #cbd5e0;
    padding: 6pt 8pt;
    text-align: left;
    vertical-align: top;
}

th {
    background-color: #edf2f7;
    font-weight: bold;
    color: #2d3748;
}

tr:nth-child(even) {
    background-color: #f7fafc;
}

.risk-high {
    background-color: #fed7d7;
    color: #c53030;
    font-weight: bold;
}

.risk-medium {
    background-color: #fefcbf;
    color: #b7791f;
}

.risk-low {
    background-color: #c6f6d5;
    color: #276749;
}

.formula {
    background-color: #ebf8ff;
    border: 1px solid #90cdf4;
    padding: 10pt;
    margin: 10pt 0;
    border-radius: 4pt;
    font-family: 'DejaVu Sans Mono', monospace;
    text-align: center;
}

.formula-result {
    font-size: 14pt;
    font-weight: bold;
    color: #2c5282;
}

.legend {
    background-color: #f7fafc;
    border: 1px solid #e2e8f0;
    padding: 10pt;
    margin: 10pt 0;
    font-size: 9pt;
}

.legend-title {
    font-weight: bold;
    margin-bottom: 5pt;
}

.page-break {
    page-break-before: always;
}

.section {
    margin-bottom: 15pt;
}

.info-grid {
    display: grid;
    grid-template-columns: 150pt 1fr;
    gap: 5pt;
}

.info-label {
    font-weight: bold;
    color: #4a5568;
}

.committee {
    margin: 15pt 0;
}

.committee-member {
    margin: 5pt 0;
}

.signature-area {
    margin-top: 40pt;
}

.signature-line {
    border-bottom: 1px solid #333;
    width: 200pt;
    margin-top: 40pt;
}

.chart-placeholder {
    height: 200pt;
    background-color: #f7fafc;
    border: 1px dashed #cbd5e0;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #a0aec0;
    margin: 10pt 0;
}

.risk-bar {
    height: 20pt;
    background-color: #e2e8f0;
    margin: 3pt 0;
    position: relative;
}

.risk-bar-fill {
    height: 100%;
    position: absolute;
    left: 0;
    top: 0;
}

.risk-bar-label {
    position: absolute;
    right: 5pt;
    top: 2pt;
    font-size: 8pt;
}

.measures-table td:first-child {
    width: 50pt;
    text-align: center;
}

.measures-table td:nth-child(2) {
    width: 40%;
}

.interpretation {
    background-color: #f0fff4;
    border-left: 4pt solid #48bb78;
    padding: 10pt;
    margin: 10pt 0;
}

.interpretation-warning {
    background-color: #fffaf0;
    border-left: 4pt solid #ed8936;
}

.interpretation-danger {
    background-color: #fff5f5;
    border-left: 4pt solid #f56565;
}
"""


def calculate_ngr(risk_values):
    """
    Calculează Nivelul Global de Risc conform formulei INCDPM:
    NGR = Σ(Ni × i²) / Σ(Ni × i)
    """
    if not risk_values:
        return 0
    
    # Calculăm distribuția
    distribution = {}
    for val in risk_values:
        distribution[val] = distribution.get(val, 0) + 1
    
    numerator = sum(count * (level ** 2) for level, count in distribution.items())
    denominator = sum(count * level for level, count in distribution.items())
    
    if denominator == 0:
        return 0
    
    return round(numerator / denominator, 2)


def get_risk_class(risk_value):
    """Returnează clasa CSS pentru nivelul de risc"""
    if risk_value >= 5:
        return 'risk-high'
    elif risk_value >= 3:
        return 'risk-medium'
    return 'risk-low'


def get_interpretation_class(ngr):
    """Returnează clasa CSS pentru interpretare"""
    if ngr >= 5:
        return 'interpretation-danger'
    elif ngr >= 3.5:
        return 'interpretation-warning'
    return 'interpretation'


def get_risk_interpretation(ngr):
    """Returnează interpretarea textuală a nivelului global de risc"""
    if ngr >= 5:
        return ("Nivelul global de risc este RIDICAT. Se impun măsuri urgente de reducere a riscurilor. "
                "Activitatea în condiții de risc ridicat nu poate fi desfășurată fără implementarea "
                "măsurilor de prevenire și protecție.")
    elif ngr >= 3.5:
        return ("Nivelul global de risc este MEDIU. Se recomandă implementarea măsurilor de prevenire "
                "pe termen mediu și monitorizarea continuă a factorilor de risc identificați.")
    else:
        return ("Nivelul global de risc este ACCEPTABIL. Se recomandă menținerea măsurilor existente "
                "și monitorizarea periodică pentru prevenirea creșterii nivelului de risc.")


def generate_workplace_pdf(workplace):
    """Generează raportul PDF pentru un loc de muncă"""
    
    # Pregătește datele
    factors = workplace.risk_factors.all().order_by('order_index')
    risk_values = [f.risk_value for f in factors]
    ngr = calculate_ngr(risk_values)
    
    # Distribuția pe niveluri
    distribution = {i: 0 for i in range(1, 8)}
    for f in factors:
        distribution[f.risk_value] = distribution.get(f.risk_value, 0) + 1
    
    # Distribuția pe componente
    component_dist = {}
    total_risk = sum(risk_values) if risk_values else 1
    for f in factors:
        comp_name = f.component.name
        component_dist[comp_name] = component_dist.get(comp_name, 0) + f.risk_value
    
    for comp in component_dist:
        component_dist[comp] = round(component_dist[comp] / total_risk * 100, 2)
    
    # Factori cu măsuri (pentru fișa de măsuri)
    factors_with_measures = []
    for f in factors:
        measures = list(f.measures.all())
        factors_with_measures.append({
            'factor': f,
            'measures': measures,
            'risk_class': get_risk_class(f.risk_value)
        })
    
    # Context pentru template
    context = {
        'workplace': workplace,
        'company': workplace.company,
        'committee_members': workplace.company.committee_members.all(),
        'factors': factors,
        'factors_with_measures': factors_with_measures,
        'ngr': ngr,
        'distribution': distribution,
        'component_distribution': component_dist,
        'interpretation': get_risk_interpretation(ngr),
        'interpretation_class': get_interpretation_class(ngr),
        'generation_date': datetime.now().strftime('%d.%m.%Y'),
        'get_risk_class': get_risk_class,
    }
    
    # Generează HTML
    html_content = render_to_string('pdf/workplace_report.html', context)
    
    # Convertește în PDF
    font_config = FontConfiguration()
    html = HTML(string=html_content)
    css = CSS(string=REPORT_CSS, font_config=font_config)
    
    pdf_buffer = BytesIO()
    html.write_pdf(pdf_buffer, stylesheets=[css], font_config=font_config)
    pdf_buffer.seek(0)
    
    return pdf_buffer.getvalue()


def generate_company_pdf(company):
    """Generează raportul PDF complet pentru o companie (toate locurile de muncă)"""
    
    workplaces_data = []
    all_risk_values = []
    
    for workplace in company.workplaces.all():
        factors = workplace.risk_factors.all().order_by('order_index')
        risk_values = [f.risk_value for f in factors]
        all_risk_values.extend(risk_values)
        ngr = calculate_ngr(risk_values)
        
        # Distribuția pe niveluri
        distribution = {i: 0 for i in range(1, 8)}
        for f in factors:
            distribution[f.risk_value] = distribution.get(f.risk_value, 0) + 1
        
        # Distribuția pe componente
        component_dist = {}
        total_risk = sum(risk_values) if risk_values else 1
        for f in factors:
            comp_name = f.component.name
            component_dist[comp_name] = component_dist.get(comp_name, 0) + f.risk_value
        
        for comp in component_dist:
            component_dist[comp] = round(component_dist[comp] / total_risk * 100, 2)
        
        # Factori cu măsuri
        factors_with_measures = []
        for f in factors:
            measures = list(f.measures.all())
            factors_with_measures.append({
                'factor': f,
                'measures': measures,
                'risk_class': get_risk_class(f.risk_value)
            })
        
        workplaces_data.append({
            'workplace': workplace,
            'factors': factors,
            'factors_with_measures': factors_with_measures,
            'ngr': ngr,
            'distribution': distribution,
            'component_distribution': component_dist,
            'interpretation': get_risk_interpretation(ngr),
            'interpretation_class': get_interpretation_class(ngr),
        })
    
    # Nivel global companie
    company_ngr = calculate_ngr(all_risk_values)
    
    context = {
        'company': company,
        'committee_members': company.committee_members.all(),
        'workplaces_data': workplaces_data,
        'company_ngr': company_ngr,
        'company_interpretation': get_risk_interpretation(company_ngr),
        'company_interpretation_class': get_interpretation_class(company_ngr),
        'generation_date': datetime.now().strftime('%d.%m.%Y'),
        'get_risk_class': get_risk_class,
    }
    
    # Generează HTML
    html_content = render_to_string('pdf/company_report.html', context)
    
    # Convertește în PDF
    font_config = FontConfiguration()
    html = HTML(string=html_content)
    css = CSS(string=REPORT_CSS, font_config=font_config)
    
    pdf_buffer = BytesIO()
    html.write_pdf(pdf_buffer, stylesheets=[css], font_config=font_config)
    pdf_buffer.seek(0)
    
    return pdf_buffer.getvalue()

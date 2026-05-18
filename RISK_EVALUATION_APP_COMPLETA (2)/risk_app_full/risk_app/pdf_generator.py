"""
Generator de rapoarte PDF pentru Evaluarea Riscurilor SSM
Conform metodologiei INCDPM București
"""
from io import BytesIO
from datetime import datetime
from django.template.loader import render_to_string
from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration

REPORT_CSS = """
@page {
    size: A4;
    margin: 2cm 1.5cm;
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
}

h2 {
    font-size: 14pt;
    color: #2c5282;
    border-bottom: 2px solid #2c5282;
    padding-bottom: 5pt;
    margin-top: 20pt;
}

h3 {
    font-size: 12pt;
    color: #2d3748;
    margin-top: 15pt;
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
    text-align: center;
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

.page-break {
    page-break-before: always;
}
"""


def calculate_ngr(risk_values):
    """Formula INCDPM: NGR = Σ(Ni × i²) / Σ(Ni × i)"""
    if not risk_values:
        return 0
    
    distribution = {}
    for val in risk_values:
        distribution[val] = distribution.get(val, 0) + 1
    
    numerator = sum(count * (level ** 2) for level, count in distribution.items())
    denominator = sum(count * level for level, count in distribution.items())
    
    if denominator == 0:
        return 0
    
    return round(numerator / denominator, 2)


def get_risk_class(risk_value):
    if risk_value >= 5:
        return 'risk-high'
    elif risk_value >= 3:
        return 'risk-medium'
    return 'risk-low'


def get_interpretation_class(ngr):
    if ngr >= 5:
        return 'interpretation-danger'
    elif ngr >= 3.5:
        return 'interpretation-warning'
    return 'interpretation'


def get_risk_interpretation(ngr, is_residual=False):
    prefix = "rezidual " if is_residual else ""
    
    if ngr >= 5:
        return (f"Nivelul global de risc {prefix}este RIDICAT. Se impun măsuri urgente de reducere a riscurilor.")
    elif ngr >= 3.5:
        return (f"Nivelul global de risc {prefix}este MEDIU. Se recomandă implementarea măsurilor de prevenire.")
    else:
        return (f"Nivelul global de risc {prefix}este ACCEPTABIL. Se recomandă menținerea măsurilor existente.")


def generate_workplace_pdf(workplace):
    """Generează raportul PDF pentru un loc de muncă"""
    
    factors = workplace.risk_factors.all().order_by('order_index')
    risk_values = [f.risk_value for f in factors]
    residual_risk_values = [f.residual_risk_value for f in factors]
    
    ngr = calculate_ngr(risk_values)
    residual_ngr = calculate_ngr(residual_risk_values)
    
    distribution = {i: 0 for i in range(1, 8)}
    for f in factors:
        distribution[f.risk_value] = distribution.get(f.risk_value, 0) + 1
    
    factors_with_measures = []
    for f in factors:
        measures = list(f.measures.all())
        factors_with_measures.append({
            'factor': f,
            'measures': measures,
            'risk_class': get_risk_class(f.risk_value),
            'residual_risk_class': get_risk_class(f.residual_risk_value)
        })
    
    context = {
        'workplace': workplace,
        'company': workplace.company,
        'committee_members': workplace.company.committee_members.all(),
        'factors': factors,
        'factors_with_measures': factors_with_measures,
        'ngr': ngr,
        'residual_ngr': residual_ngr,
        'distribution': distribution,
        'interpretation': get_risk_interpretation(ngr),
        'interpretation_class': get_interpretation_class(ngr),
        'residual_interpretation': get_risk_interpretation(residual_ngr, is_residual=True),
        'generation_date': datetime.now().strftime('%d.%m.%Y'),
        'get_risk_class': get_risk_class,
    }
    
    html_content = render_to_string('pdf/workplace_report.html', context)
    
    font_config = FontConfiguration()
    html = HTML(string=html_content)
    css = CSS(string=REPORT_CSS, font_config=font_config)
    
    pdf_buffer = BytesIO()
    html.write_pdf(pdf_buffer, stylesheets=[css], font_config=font_config)
    pdf_buffer.seek(0)
    
    return pdf_buffer.getvalue()


def generate_company_pdf(company):
    """Generează raportul PDF complet pentru o companie"""
    
    workplaces_data = []
    all_risk_values = []
    all_residual_risk_values = []
    
    for workplace in company.workplaces.all():
        factors = workplace.risk_factors.all().order_by('order_index')
        risk_values = [f.risk_value for f in factors]
        residual_risk_values = [f.residual_risk_value for f in factors]
        
        all_risk_values.extend(risk_values)
        all_residual_risk_values.extend(residual_risk_values)
        
        ngr = calculate_ngr(risk_values)
        residual_ngr = calculate_ngr(residual_risk_values)
        
        factors_with_measures = []
        for f in factors:
            measures = list(f.measures.all())
            factors_with_measures.append({
                'factor': f,
                'measures': measures,
                'risk_class': get_risk_class(f.risk_value),
                'residual_risk_class': get_risk_class(f.residual_risk_value)
            })
        
        workplaces_data.append({
            'workplace': workplace,
            'factors': factors,
            'factors_with_measures': factors_with_measures,
            'ngr': ngr,
            'residual_ngr': residual_ngr,
            'interpretation': get_risk_interpretation(ngr),
            'interpretation_class': get_interpretation_class(ngr),
        })
    
    company_ngr = calculate_ngr(all_risk_values)
    company_residual_ngr = calculate_ngr(all_residual_risk_values)
    
    context = {
        'company': company,
        'committee_members': company.committee_members.all(),
        'workplaces_data': workplaces_data,
        'company_ngr': company_ngr,
        'company_residual_ngr': company_residual_ngr,
        'company_interpretation': get_risk_interpretation(company_ngr),
        'company_interpretation_class': get_interpretation_class(company_ngr),
        'generation_date': datetime.now().strftime('%d.%m.%Y'),
        'get_risk_class': get_risk_class,
    }
    
    html_content = render_to_string('pdf/company_report.html', context)
    
    font_config = FontConfiguration()
    html = HTML(string=html_content)
    css = CSS(string=REPORT_CSS, font_config=font_config)
    
    pdf_buffer = BytesIO()
    html.write_pdf(pdf_buffer, stylesheets=[css], font_config=font_config)
    pdf_buffer.seek(0)
    
    return pdf_buffer.getvalue()

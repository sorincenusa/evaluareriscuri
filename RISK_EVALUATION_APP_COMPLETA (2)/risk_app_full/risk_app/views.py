"""
Views pentru Platforma Evaluare Riscuri SSM
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.db.models import Count
from django.utils import timezone
import json

from .models import (
    Company, CommitteeMember, Workplace, RiskFactor, Measure,
    RiskComponent, RiskType, MeasureType, RiskMatrix, 
    Checklist, ChecklistItem, Report, MeasureSuggestion,
    ImportTemplate, ImportLog
)
from .forms import (
    CustomUserCreationForm, CustomAuthenticationForm, CompanyForm, 
    CommitteeMemberFormSet, WorkplaceForm, RiskFactorForm, MeasureForm,
    MeasureFormSet, ChecklistForm, ChecklistItemForm, ImportChecklistForm
)
from .pdf_generator import generate_workplace_pdf, generate_company_pdf


# ============== AUTENTIFICARE ==============

def register_view(request):
    """Înregistrare utilizator nou"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Cont creat cu succes!')
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'risk_app/register.html', {'form': form})


def login_view(request):
    """Autentificare utilizator"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Bine ai venit, {user.get_full_name() or user.username}!')
            return redirect('dashboard')
    else:
        form = CustomAuthenticationForm()
    
    return render(request, 'risk_app/login.html', {'form': form})


def logout_view(request):
    """Deconectare utilizator"""
    logout(request)
    messages.info(request, 'Te-ai deconectat.')
    return redirect('login')


# ============== DASHBOARD ==============

@login_required
def dashboard(request):
    """Pagina principală - Dashboard"""
    companies = Company.objects.filter(created_by=request.user).annotate(
        workplace_count=Count('workplaces'),
        factor_count=Count('workplaces__risk_factors')
    )
    
    total_companies = companies.count()
    total_workplaces = Workplace.objects.filter(company__created_by=request.user).count()
    total_factors = RiskFactor.objects.filter(workplace__company__created_by=request.user).count()
    
    recent_factors = RiskFactor.objects.filter(
        workplace__company__created_by=request.user
    ).order_by('-created_at')[:5]
    
    context = {
        'companies': companies,
        'total_companies': total_companies,
        'total_workplaces': total_workplaces,
        'total_factors': total_factors,
        'recent_factors': recent_factors,
    }
    return render(request, 'risk_app/dashboard.html', context)


# ============== COMPANII ==============

@login_required
def company_list(request):
    """Lista companiilor"""
    companies = Company.objects.filter(created_by=request.user).annotate(
        workplace_count=Count('workplaces')
    )
    return render(request, 'risk_app/company_list.html', {'companies': companies})


@login_required
def company_create(request):
    """Creare companie nouă"""
    if request.method == 'POST':
        form = CompanyForm(request.POST)
        formset = CommitteeMemberFormSet(request.POST)
        if form.is_valid():
            company = form.save(commit=False)
            company.created_by = request.user
            company.save()
            
            formset = CommitteeMemberFormSet(request.POST, instance=company)
            if formset.is_valid():
                formset.save()
            
            messages.success(request, f'Compania "{company.name}" a fost creată.')
            return redirect('company_detail', pk=company.pk)
    else:
        form = CompanyForm()
        formset = CommitteeMemberFormSet()
    
    return render(request, 'risk_app/company_form.html', {
        'form': form, 
        'formset': formset,
        'title': 'Adaugă companie'
    })


@login_required
def company_detail(request, pk):
    """Detalii companie"""
    company = get_object_or_404(Company, pk=pk, created_by=request.user)
    workplaces = company.workplaces.annotate(
        factor_count=Count('risk_factors')
    )
    
    for wp in workplaces:
        wp.global_risk = wp.get_global_risk()
        wp.residual_global_risk = wp.get_residual_global_risk()
    
    return render(request, 'risk_app/company_detail.html', {
        'company': company,
        'workplaces': workplaces,
        'global_risk': company.get_global_risk(),
        'residual_global_risk': company.get_residual_global_risk()
    })


@login_required
def company_edit(request, pk):
    """Editare companie"""
    company = get_object_or_404(Company, pk=pk, created_by=request.user)
    
    if request.method == 'POST':
        form = CompanyForm(request.POST, instance=company)
        formset = CommitteeMemberFormSet(request.POST, instance=company)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, 'Compania a fost actualizată.')
            return redirect('company_detail', pk=pk)
    else:
        form = CompanyForm(instance=company)
        formset = CommitteeMemberFormSet(instance=company)
    
    return render(request, 'risk_app/company_form.html', {
        'form': form,
        'formset': formset,
        'company': company,
        'title': 'Editează companie'
    })


@login_required
def company_delete(request, pk):
    """Ștergere companie"""
    company = get_object_or_404(Company, pk=pk, created_by=request.user)
    
    if request.method == 'POST':
        name = company.name
        company.delete()
        messages.success(request, f'Compania "{name}" a fost ștearsă.')
        return redirect('company_list')
    
    return render(request, 'risk_app/company_confirm_delete.html', {'company': company})


# ============== LOCURI DE MUNCĂ ==============

@login_required
def workplace_create(request, company_pk):
    """Creare loc de muncă nou"""
    company = get_object_or_404(Company, pk=company_pk, created_by=request.user)
    
    if request.method == 'POST':
        form = WorkplaceForm(request.POST)
        if form.is_valid():
            workplace = form.save(commit=False)
            workplace.company = company
            workplace.save()
            messages.success(request, f'Postul "{workplace.title}" a fost creat.')
            return redirect('workplace_detail', pk=workplace.pk)
    else:
        form = WorkplaceForm()
    
    return render(request, 'risk_app/workplace_form.html', {
        'form': form,
        'company': company,
        'title': 'Adaugă loc de muncă'
    })


@login_required
def workplace_detail(request, pk):
    """Detalii loc de muncă - Pagina de evaluare"""
    workplace = get_object_or_404(Workplace, pk=pk, company__created_by=request.user)
    
    components = RiskComponent.objects.all().order_by('order')
    factors_by_component = {}
    for comp in components:
        factors_by_component[comp] = workplace.risk_factors.filter(component=comp).order_by('order_index')
    
    all_factors = workplace.risk_factors.all().order_by('order_index')
    all_measures = workplace.get_all_measures()
    
    return render(request, 'risk_app/workplace_detail.html', {
        'workplace': workplace,
        'components': components,
        'factors_by_component': factors_by_component,
        'all_factors': all_factors,
        'all_measures': all_measures,
        'global_risk': workplace.get_global_risk(),
        'residual_global_risk': workplace.get_residual_global_risk(),
        'risk_distribution': workplace.get_risk_distribution(),
        'residual_risk_distribution': workplace.get_residual_risk_distribution(),
        'component_distribution': workplace.get_component_distribution(),
    })


@login_required
def workplace_edit(request, pk):
    """Editare loc de muncă"""
    workplace = get_object_or_404(Workplace, pk=pk, company__created_by=request.user)
    
    if request.method == 'POST':
        form = WorkplaceForm(request.POST, instance=workplace)
        if form.is_valid():
            form.save()
            messages.success(request, 'Postul a fost actualizat.')
            return redirect('workplace_detail', pk=pk)
    else:
        form = WorkplaceForm(instance=workplace)
    
    return render(request, 'risk_app/workplace_form.html', {
        'form': form,
        'workplace': workplace,
        'company': workplace.company,
        'title': 'Editează loc de muncă'
    })


@login_required
def workplace_delete(request, pk):
    """Ștergere loc de muncă"""
    workplace = get_object_or_404(Workplace, pk=pk, company__created_by=request.user)
    company = workplace.company
    
    if request.method == 'POST':
        title = workplace.title
        workplace.delete()
        messages.success(request, f'Postul "{title}" a fost șters.')
        return redirect('company_detail', pk=company.pk)
    
    return render(request, 'risk_app/workplace_confirm_delete.html', {'workplace': workplace})


# ============== FACTORI DE RISC ==============

@login_required
def risk_factor_create(request, workplace_pk):
    """Adăugare factor de risc"""
    workplace = get_object_or_404(Workplace, pk=workplace_pk, company__created_by=request.user)
    
    if request.method == 'POST':
        form = RiskFactorForm(request.POST)
        formset = MeasureFormSet(request.POST)
        if form.is_valid():
            factor = form.save(commit=False)
            factor.workplace = workplace
            factor.created_by = request.user
            factor.save()
            
            formset = MeasureFormSet(request.POST, instance=factor)
            if formset.is_valid():
                formset.save()
            
            messages.success(request, 'Factorul de risc a fost adăugat.')
            return redirect('workplace_detail', pk=workplace.pk)
    else:
        form = RiskFactorForm()
        formset = MeasureFormSet()
    
    measure_suggestions = MeasureSuggestion.objects.all().select_related('measure_type', 'risk_type')
    
    return render(request, 'risk_app/risk_factor_form.html', {
        'form': form,
        'formset': formset,
        'workplace': workplace,
        'title': 'Adaugă factor de risc',
        'measure_suggestions': measure_suggestions,
    })


@login_required
def risk_factor_edit(request, pk):
    """Editare factor de risc cu măsuri"""
    factor = get_object_or_404(RiskFactor, pk=pk, workplace__company__created_by=request.user)
    
    if request.method == 'POST':
        form = RiskFactorForm(request.POST, instance=factor)
        formset = MeasureFormSet(request.POST, instance=factor)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, 'Factorul de risc a fost actualizat.')
            return redirect('workplace_detail', pk=factor.workplace.pk)
    else:
        form = RiskFactorForm(instance=factor)
        formset = MeasureFormSet(instance=factor)
    
    measure_suggestions = MeasureSuggestion.objects.filter(
        risk_type=factor.risk_type
    ).select_related('measure_type') | MeasureSuggestion.objects.filter(
        risk_type__isnull=True
    ).select_related('measure_type')
    
    return render(request, 'risk_app/risk_factor_form.html', {
        'form': form,
        'formset': formset,
        'factor': factor,
        'workplace': factor.workplace,
        'title': 'Editează factor de risc',
        'measure_suggestions': measure_suggestions,
    })


@login_required
def risk_factor_delete(request, pk):
    """Ștergere factor de risc"""
    factor = get_object_or_404(RiskFactor, pk=pk, workplace__company__created_by=request.user)
    workplace = factor.workplace
    
    if request.method == 'POST':
        factor.delete()
        for i, f in enumerate(workplace.risk_factors.order_by('order_index'), 1):
            f.order_index = i
            f.save(update_fields=['order_index'])
        
        messages.success(request, 'Factorul de risc a fost șters.')
        return redirect('workplace_detail', pk=workplace.pk)
    
    return render(request, 'risk_app/risk_factor_confirm_delete.html', {'factor': factor})


# ============== API ENDPOINTS ==============

@login_required
def get_risk_types(request):
    """API pentru obținerea tipurilor de risc filtrate după componentă"""
    component_id = request.GET.get('component_id')
    if component_id:
        risk_types = RiskType.objects.filter(component_id=component_id).values('id', 'name')
        return JsonResponse(list(risk_types), safe=False)
    return JsonResponse([], safe=False)


@login_required
def get_risk_value(request):
    """API pentru calculul valorii de risc din matrice"""
    severity = request.GET.get('severity')
    probability = request.GET.get('probability')
    
    if severity and probability:
        try:
            risk_value = RiskMatrix.get_risk_value(int(severity), int(probability))
            return JsonResponse({'risk_value': risk_value})
        except (ValueError, TypeError):
            pass
    
    return JsonResponse({'risk_value': None})


@login_required
def get_measure_suggestions(request):
    """API pentru obținerea sugestiilor de măsuri"""
    risk_type_id = request.GET.get('risk_type_id')
    
    if risk_type_id:
        suggestions = MeasureSuggestion.objects.filter(
            risk_type_id=risk_type_id
        ).select_related('measure_type').values('id', 'description', 'measure_type__name')
    else:
        suggestions = MeasureSuggestion.objects.filter(
            risk_type__isnull=True
        ).select_related('measure_type').values('id', 'description', 'measure_type__name')
    
    return JsonResponse(list(suggestions), safe=False)


# ============== LISTE DE VERIFICARE ==============

@login_required
def checklist_list(request):
    """Lista listelor de verificare"""
    checklists = Checklist.objects.annotate(item_count=Count('items'))
    return render(request, 'risk_app/checklist_list.html', {'checklists': checklists})


@login_required
def checklist_create(request):
    """Creare listă de verificare"""
    if request.method == 'POST':
        form = ChecklistForm(request.POST)
        if form.is_valid():
            checklist = form.save(commit=False)
            checklist.created_by = request.user
            checklist.save()
            messages.success(request, 'Lista de verificare a fost creată.')
            return redirect('checklist_detail', pk=checklist.pk)
    else:
        form = ChecklistForm()
    
    return render(request, 'risk_app/checklist_form.html', {
        'form': form,
        'title': 'Adaugă listă de verificare'
    })


@login_required
def checklist_detail(request, pk):
    """Detalii listă de verificare"""
    checklist = get_object_or_404(Checklist, pk=pk)
    
    components = RiskComponent.objects.all().order_by('order')
    items_by_component = {}
    for comp in components:
        items_by_component[comp] = checklist.items.filter(component=comp)
    
    return render(request, 'risk_app/checklist_detail.html', {
        'checklist': checklist,
        'components': components,
        'items_by_component': items_by_component,
    })


@login_required
def checklist_item_create(request, checklist_pk):
    """Adăugare element la listă"""
    checklist = get_object_or_404(Checklist, pk=checklist_pk)
    
    if request.method == 'POST':
        form = ChecklistItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.checklist = checklist
            item.save()
            messages.success(request, 'Elementul a fost adăugat.')
            return redirect('checklist_detail', pk=checklist.pk)
    else:
        form = ChecklistItemForm()
    
    return render(request, 'risk_app/checklist_item_form.html', {
        'form': form,
        'checklist': checklist,
        'title': 'Adaugă element'
    })


@login_required
def import_checklist(request, workplace_pk):
    """Import listă de verificare în loc de muncă"""
    workplace = get_object_or_404(Workplace, pk=workplace_pk, company__created_by=request.user)
    
    if request.method == 'POST':
        form = ImportChecklistForm(request.POST)
        if form.is_valid():
            checklist = form.cleaned_data['checklist']
            
            for item in checklist.items.all():
                RiskFactor.objects.create(
                    workplace=workplace,
                    component=item.component,
                    risk_type=item.risk_type,
                    description=item.description,
                    severity=item.default_severity,
                    probability=item.default_probability,
                    created_by=request.user
                )
            
            messages.success(request, f'{checklist.items.count()} factori de risc au fost importați.')
            return redirect('workplace_detail', pk=workplace.pk)
    else:
        form = ImportChecklistForm()
    
    return render(request, 'risk_app/import_checklist.html', {
        'form': form,
        'workplace': workplace,
    })


# ============== RAPOARTE PDF ==============

@login_required
def generate_report_workplace(request, pk):
    """Generează raport PDF pentru un loc de muncă"""
    workplace = get_object_or_404(Workplace, pk=pk, company__created_by=request.user)
    
    try:
        pdf_content = generate_workplace_pdf(workplace)
        
        response = HttpResponse(pdf_content, content_type='application/pdf')
        filename = f'raport_{workplace.company.name}_{workplace.title}.pdf'.replace(' ', '_')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
    except Exception as e:
        messages.error(request, f'Eroare la generarea raportului: {str(e)}')
        return redirect('workplace_detail', pk=pk)


@login_required
def generate_report_company(request, pk):
    """Generează raport PDF pentru întreaga companie"""
    company = get_object_or_404(Company, pk=pk, created_by=request.user)
    
    try:
        pdf_content = generate_company_pdf(company)
        
        response = HttpResponse(pdf_content, content_type='application/pdf')
        filename = f'raport_complet_{company.name}.pdf'.replace(' ', '_')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
    except Exception as e:
        messages.error(request, f'Eroare la generarea raportului: {str(e)}')
        return redirect('company_detail', pk=pk)


# ============== IMPORT ==============

@login_required
def import_dashboard(request):
    """Dashboard pentru import"""
    # Verifică dependențele - folosim nume fără cratime!
    dependencies = {
        'PyPDF2': False,
        'docx': False,
        'anthropic': False,
    }
    
    try:
        import PyPDF2
        dependencies['PyPDF2'] = True
    except ImportError:
        pass
    
    try:
        import docx
        dependencies['docx'] = True
    except ImportError:
        pass
    
    try:
        import anthropic
        dependencies['anthropic'] = True
    except ImportError:
        pass
    
    all_deps_ok = all(dependencies.values())
    
    templates = ImportTemplate.objects.all()[:6]
    recent_imports = ImportLog.objects.filter(created_by=request.user).order_by('-created_at')[:5]
    
    return render(request, 'risk_app/import/dashboard.html', {
        'dependencies': dependencies,
        'all_deps_ok': all_deps_ok,
        'templates': templates,
        'recent_imports': recent_imports,
    })


@login_required
def import_template(request):
    """Import template din JSON/CSV"""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        template_type = request.POST.get('template_type', 'checklist')
        industry = request.POST.get('industry', '').strip()
        is_public = request.POST.get('is_public') == 'on'
        uploaded_file = request.FILES.get('file')
        
        if not name:
            messages.error(request, 'Numele template-ului este obligatoriu.')
            return redirect('import_template')
        
        if not uploaded_file:
            messages.error(request, 'Selectați un fișier.')
            return redirect('import_template')
        
        try:
            content = uploaded_file.read().decode('utf-8')
            
            if uploaded_file.name.endswith('.json'):
                data = json.loads(content)
            elif uploaded_file.name.endswith('.csv'):
                # Parse CSV simplu
                import csv
                from io import StringIO
                reader = csv.DictReader(StringIO(content))
                data = {'items': list(reader)}
            else:
                messages.error(request, 'Format neacceptat. Folosiți JSON sau CSV.')
                return redirect('import_template')
            
            template = ImportTemplate.objects.create(
                name=name,
                description=description,
                template_type=template_type,
                industry=industry,
                data=data,
                is_public=is_public,
                created_by=request.user
            )
            
            ImportLog.objects.create(
                source_type='template',
                source_name=uploaded_file.name,
                status='completed',
                items_found=template.get_item_count(),
                items_imported=template.get_item_count(),
                created_by=request.user,
                completed_at=timezone.now()
            )
            
            messages.success(request, f'Template "{name}" importat cu succes!')
            return redirect('template_list')
            
        except json.JSONDecodeError:
            messages.error(request, 'Fișierul JSON nu este valid.')
        except Exception as e:
            messages.error(request, f'Eroare la import: {str(e)}')
        
        return redirect('import_template')
    
    return render(request, 'risk_app/import/template.html')


@login_required
def template_list(request):
    """Lista template-urilor de import"""
    templates = ImportTemplate.objects.all()
    return render(request, 'risk_app/import/template_list.html', {
        'templates': templates
    })


@login_required
def template_delete(request, pk):
    """Ștergere template"""
    template = get_object_or_404(ImportTemplate, pk=pk)
    
    if template.created_by != request.user and not request.user.is_staff:
        messages.error(request, 'Nu aveți permisiunea să ștergeți acest template.')
        return redirect('template_list')
    
    if request.method == 'POST':
        name = template.name
        template.delete()
        messages.success(request, f'Template-ul "{name}" a fost șters.')
        return redirect('template_list')
    
    return render(request, 'risk_app/import/template_confirm_delete.html', {
        'template': template
    })


@login_required
def apply_template(request, template_pk, workplace_pk):
    """Aplică un template la un loc de muncă"""
    template = get_object_or_404(ImportTemplate, pk=template_pk)
    workplace = get_object_or_404(Workplace, pk=workplace_pk, company__created_by=request.user)
    
    if request.method == 'POST':
        items = template.data.get('items', [])
        imported = 0
        
        for item in items:
            try:
                component = RiskComponent.objects.get(name__icontains=item.get('component', ''))
                risk_type = RiskType.objects.filter(
                    component=component,
                    name__icontains=item.get('risk_type', '')
                ).first()
                
                if not risk_type:
                    risk_type = component.risk_types.first()
                
                if risk_type:
                    RiskFactor.objects.create(
                        workplace=workplace,
                        component=component,
                        risk_type=risk_type,
                        description=item.get('description', ''),
                        severity=int(item.get('default_severity', item.get('severity', 3))),
                        probability=int(item.get('default_probability', item.get('probability', 3))),
                        created_by=request.user
                    )
                    imported += 1
            except Exception:
                continue
        
        messages.success(request, f'{imported} factori de risc importați din template.')
        return redirect('workplace_detail', pk=workplace.pk)
    
    return render(request, 'risk_app/import/apply_template.html', {
        'template': template,
        'workplace': workplace,
        'items': template.data.get('items', [])
    })


@login_required
def import_document(request):
    """Import document cu AI (PDF/DOCX)"""
    # Verifică dependențele
    deps_ok = True
    try:
        import PyPDF2
        import docx
        import anthropic
    except ImportError:
        deps_ok = False
    
    if not deps_ok:
        messages.error(request, 'Lipsesc dependențele necesare (PyPDF2, python-docx, anthropic).')
        return redirect('import_dashboard')
    
    companies = Company.objects.filter(created_by=request.user)
    
    if request.method == 'POST':
        uploaded_file = request.FILES.get('file')
        company_id = request.POST.get('company')
        api_key = request.POST.get('api_key', '').strip()
        
        if not uploaded_file:
            messages.error(request, 'Selectați un fișier.')
            return redirect('import_document')
        
        # Creează log
        import_log = ImportLog.objects.create(
            source_type='document',
            source_name=uploaded_file.name,
            status='processing',
            created_by=request.user
        )
        
        if company_id:
            import_log.company = Company.objects.filter(pk=company_id, created_by=request.user).first()
            import_log.save()
        
        try:
            # Extrage text din document
            text = ''
            if uploaded_file.name.endswith('.pdf'):
                import PyPDF2
                from io import BytesIO
                pdf_reader = PyPDF2.PdfReader(BytesIO(uploaded_file.read()))
                for page in pdf_reader.pages:
                    text += page.extract_text() + '\n'
            elif uploaded_file.name.endswith('.docx'):
                import docx
                from io import BytesIO
                doc = docx.Document(BytesIO(uploaded_file.read()))
                text = '\n'.join([para.text for para in doc.paragraphs])
            elif uploaded_file.name.endswith('.txt'):
                text = uploaded_file.read().decode('utf-8')
            else:
                import_log.status = 'failed'
                import_log.error_message = 'Format neacceptat'
                import_log.save()
                messages.error(request, 'Format neacceptat. Folosiți PDF, DOCX sau TXT.')
                return redirect('import_document')
            
            if not text.strip():
                import_log.status = 'failed'
                import_log.error_message = 'Nu s-a putut extrage text din document'
                import_log.save()
                messages.error(request, 'Nu s-a putut extrage text din document.')
                return redirect('import_document')
            
            # Folosește Claude pentru extracție
            import anthropic
            client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()
            
            prompt = f"""Analizează următorul document de evaluare a riscurilor profesionale și extrage informațiile în format JSON.

Document:
{text[:15000]}

Extrage în următorul format JSON (doar JSON, fără alte explicații):
{{
    "company": {{
        "name": "Numele companiei",
        "description": "Descrierea activității"
    }},
    "workplaces": [
        {{
            "title": "Denumirea postului",
            "location": "Locația",
            "factors": [
                {{
                    "component": "Executant/Sarcini de muncă/Mijloace de producție/Mediul de muncă",
                    "risk_type": "Tipul de risc",
                    "description": "Descrierea factorului de risc",
                    "severity": 1-7,
                    "probability": 1-7,
                    "measures": ["Măsura 1", "Măsura 2"]
                }}
            ]
        }}
    ]
}}"""
            
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = response.content[0].text
            
            # Extrage JSON din răspuns
            import re
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if json_match:
                extracted_data = json.loads(json_match.group())
            else:
                raise ValueError("Nu s-a găsit JSON valid în răspuns")
            
            # Calculează elemente găsite
            items_found = 0
            for wp in extracted_data.get('workplaces', []):
                items_found += len(wp.get('factors', []))
            
            import_log.extracted_data = extracted_data
            import_log.items_found = items_found
            import_log.status = 'review'
            import_log.save()
            
            messages.success(request, f'Document analizat! {items_found} factori de risc găsiți. Revizuiește datele.')
            return redirect('import_review', pk=import_log.pk)
            
        except anthropic.APIError as e:
            import_log.status = 'failed'
            import_log.error_message = f'Eroare API Anthropic: {str(e)}'
            import_log.save()
            messages.error(request, f'Eroare API: {str(e)}')
        except Exception as e:
            import_log.status = 'failed'
            import_log.error_message = str(e)
            import_log.save()
            messages.error(request, f'Eroare: {str(e)}')
        
        return redirect('import_document')
    
    return render(request, 'risk_app/import/document.html', {
        'companies': companies
    })


@login_required
def import_review(request, pk):
    """Revizuire date extrase înainte de import"""
    import_log = get_object_or_404(ImportLog, pk=pk, created_by=request.user)
    
    if import_log.status not in ['review', 'pending']:
        messages.info(request, 'Acest import a fost deja procesat.')
        return redirect('import_dashboard')
    
    companies = Company.objects.filter(created_by=request.user)
    extracted = import_log.extracted_data
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'cancel':
            import_log.status = 'failed'
            import_log.error_message = 'Anulat de utilizator'
            import_log.save()
            messages.info(request, 'Importul a fost anulat.')
            return redirect('import_dashboard')
        
        if action == 'import':
            company_id = request.POST.get('company')
            create_new = request.POST.get('create_new_company') == 'on'
            
            try:
                if create_new and extracted.get('company'):
                    company = Company.objects.create(
                        name=extracted['company'].get('name', 'Companie importată'),
                        description=extracted['company'].get('description', ''),
                        created_by=request.user
                    )
                elif company_id:
                    company = Company.objects.get(pk=company_id, created_by=request.user)
                else:
                    messages.error(request, 'Selectați o companie sau creați una nouă.')
                    return redirect('import_review', pk=pk)
                
                import_log.company = company
                
                imported = 0
                for wp_data in extracted.get('workplaces', []):
                    workplace = Workplace.objects.create(
                        company=company,
                        title=wp_data.get('title', 'Post importat'),
                        location=wp_data.get('location', '')
                    )
                    
                    for factor_data in wp_data.get('factors', []):
                        try:
                            component = RiskComponent.objects.filter(
                                name__icontains=factor_data.get('component', '')[:20]
                            ).first()
                            
                            if not component:
                                component = RiskComponent.objects.first()
                            
                            risk_type = None
                            if component:
                                risk_type = RiskType.objects.filter(
                                    component=component,
                                    name__icontains=factor_data.get('risk_type', '')[:20]
                                ).first()
                                if not risk_type:
                                    risk_type = component.risk_types.first()
                            
                            if component and risk_type:
                                factor = RiskFactor.objects.create(
                                    workplace=workplace,
                                    component=component,
                                    risk_type=risk_type,
                                    description=factor_data.get('description', ''),
                                    severity=min(7, max(1, int(factor_data.get('severity', 3)))),
                                    probability=min(7, max(1, int(factor_data.get('probability', 3)))),
                                    created_by=request.user
                                )
                                
                                for measure_text in factor_data.get('measures', []):
                                    if measure_text:
                                        Measure.objects.create(
                                            risk_factor=factor,
                                            description=measure_text
                                        )
                                
                                imported += 1
                        except Exception:
                            continue
                
                import_log.items_imported = imported
                import_log.status = 'completed'
                import_log.completed_at = timezone.now()
                import_log.save()
                
                messages.success(request, f'Import finalizat! {imported} factori de risc importați.')
                return redirect('company_detail', pk=company.pk)
                
            except Exception as e:
                import_log.status = 'failed'
                import_log.error_message = str(e)
                import_log.save()
                messages.error(request, f'Eroare la import: {str(e)}')
    
    return render(request, 'risk_app/import/review.html', {
        'import_log': import_log,
        'extracted': extracted,
        'companies': companies
    })


@login_required
def export_workplace_json(request, pk):
    """Exportă un loc de muncă în format JSON"""
    workplace = get_object_or_404(Workplace, pk=pk, company__created_by=request.user)
    
    data = {
        'workplace': {
            'title': workplace.title,
            'location': workplace.location,
            'sector': workplace.sector,
            'workers_count': workplace.workers_count,
            'hours_per_day': workplace.hours_per_day,
        },
        'items': []
    }
    
    for factor in workplace.risk_factors.all():
        item = {
            'component': factor.component.name,
            'risk_type': factor.risk_type.name,
            'description': factor.description,
            'severity': factor.severity,
            'probability': factor.probability,
            'residual_severity': factor.residual_severity,
            'residual_probability': factor.residual_probability,
            'measures': [m.description for m in factor.measures.all()]
        }
        data['items'].append(item)
    
    response = HttpResponse(
        json.dumps(data, ensure_ascii=False, indent=2),
        content_type='application/json'
    )
    filename = f'export_{workplace.title}.json'.replace(' ', '_')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response

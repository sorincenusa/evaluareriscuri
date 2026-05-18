"""
Views pentru Platforma Evaluare Riscuri SSM
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.db.models import Count, Avg
from django.core.paginator import Paginator

from .models import (
    Company, CommitteeMember, Workplace, RiskFactor, Measure,
    RiskComponent, RiskType, MeasureType, RiskMatrix, 
    Checklist, ChecklistItem, Report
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
    
    # Statistici generale
    total_companies = companies.count()
    total_workplaces = Workplace.objects.filter(company__created_by=request.user).count()
    total_factors = RiskFactor.objects.filter(workplace__company__created_by=request.user).count()
    
    # Ultimele activități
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
    
    # Calculează riscul global pentru fiecare post
    for wp in workplaces:
        wp.global_risk = wp.get_global_risk()
    
    return render(request, 'risk_app/company_detail.html', {
        'company': company,
        'workplaces': workplaces,
        'global_risk': company.get_global_risk()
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
    
    # Grupează factorii pe componente
    components = RiskComponent.objects.all().order_by('order')
    factors_by_component = {}
    for comp in components:
        factors_by_component[comp] = workplace.risk_factors.filter(component=comp).order_by('order_index')
    
    return render(request, 'risk_app/workplace_detail.html', {
        'workplace': workplace,
        'components': components,
        'factors_by_component': factors_by_component,
        'global_risk': workplace.get_global_risk(),
        'risk_distribution': workplace.get_risk_distribution(),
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
        if form.is_valid():
            factor = form.save(commit=False)
            factor.workplace = workplace
            factor.created_by = request.user
            factor.save()
            messages.success(request, 'Factorul de risc a fost adăugat.')
            return redirect('workplace_detail', pk=workplace.pk)
    else:
        form = RiskFactorForm()
    
    return render(request, 'risk_app/risk_factor_form.html', {
        'form': form,
        'workplace': workplace,
        'title': 'Adaugă factor de risc'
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
    
    return render(request, 'risk_app/risk_factor_form.html', {
        'form': form,
        'formset': formset,
        'factor': factor,
        'workplace': factor.workplace,
        'title': 'Editează factor de risc'
    })


@login_required
def risk_factor_delete(request, pk):
    """Ștergere factor de risc"""
    factor = get_object_or_404(RiskFactor, pk=pk, workplace__company__created_by=request.user)
    workplace = factor.workplace
    
    if request.method == 'POST':
        factor.delete()
        # Reindexează factorii rămași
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
    
    # Grupează elementele pe componente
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
            
            # Importă toate elementele din listă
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

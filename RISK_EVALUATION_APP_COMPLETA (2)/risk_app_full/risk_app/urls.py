"""
URL configuration pentru risk_app
"""
from django.urls import path
from . import views

urlpatterns = [
    # Autentificare
    path('', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Companii
    path('companies/', views.company_list, name='company_list'),
    path('companies/new/', views.company_create, name='company_create'),
    path('companies/<int:pk>/', views.company_detail, name='company_detail'),
    path('companies/<int:pk>/edit/', views.company_edit, name='company_edit'),
    path('companies/<int:pk>/delete/', views.company_delete, name='company_delete'),
    path('companies/<int:pk>/report/', views.generate_report_company, name='generate_report_company'),
    
    # Locuri de muncă
    path('companies/<int:company_pk>/workplaces/new/', views.workplace_create, name='workplace_create'),
    path('workplaces/<int:pk>/', views.workplace_detail, name='workplace_detail'),
    path('workplaces/<int:pk>/edit/', views.workplace_edit, name='workplace_edit'),
    path('workplaces/<int:pk>/delete/', views.workplace_delete, name='workplace_delete'),
    path('workplaces/<int:pk>/report/', views.generate_report_workplace, name='generate_report_workplace'),
    path('workplaces/<int:workplace_pk>/import-checklist/', views.import_checklist, name='import_checklist'),
    path('workplaces/<int:pk>/export/', views.export_workplace_json, name='export_workplace_json'),
    
    # Factori de risc
    path('workplaces/<int:workplace_pk>/factors/new/', views.risk_factor_create, name='risk_factor_create'),
    path('factors/<int:pk>/edit/', views.risk_factor_edit, name='risk_factor_edit'),
    path('factors/<int:pk>/delete/', views.risk_factor_delete, name='risk_factor_delete'),
    
    # Liste de verificare
    path('checklists/', views.checklist_list, name='checklist_list'),
    path('checklists/new/', views.checklist_create, name='checklist_create'),
    path('checklists/<int:pk>/', views.checklist_detail, name='checklist_detail'),
    path('checklists/<int:checklist_pk>/items/new/', views.checklist_item_create, name='checklist_item_create'),
    
    # Import
    path('import/', views.import_dashboard, name='import_dashboard'),
    path('import/document/', views.import_document, name='import_document'),
    path('import/template/', views.import_template, name='import_template'),
    path('import/templates/', views.template_list, name='template_list'),
    path('import/templates/<int:pk>/delete/', views.template_delete, name='template_delete'),
    path('import/templates/<int:template_pk>/apply/<int:workplace_pk>/', views.apply_template, name='apply_template'),
    path('import/review/<int:pk>/', views.import_review, name='import_review'),
    
    # API
    path('api/risk-types/', views.get_risk_types, name='api_risk_types'),
    path('api/risk-value/', views.get_risk_value, name='api_risk_value'),
    path('api/measure-suggestions/', views.get_measure_suggestions, name='api_measure_suggestions'),
]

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
    
    # Factori de risc
    path('workplaces/<int:workplace_pk>/factors/new/', views.risk_factor_create, name='risk_factor_create'),
    path('factors/<int:pk>/edit/', views.risk_factor_edit, name='risk_factor_edit'),
    path('factors/<int:pk>/delete/', views.risk_factor_delete, name='risk_factor_delete'),
    
    # Liste de verificare
    path('checklists/', views.checklist_list, name='checklist_list'),
    path('checklists/new/', views.checklist_create, name='checklist_create'),
    path('checklists/<int:pk>/', views.checklist_detail, name='checklist_detail'),
    path('checklists/<int:checklist_pk>/items/new/', views.checklist_item_create, name='checklist_item_create'),
    
    # API
    path('api/risk-types/', views.get_risk_types, name='api_risk_types'),
    path('api/risk-value/', views.get_risk_value, name='api_risk_value'),
]

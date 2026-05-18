"""
Django Admin configuration pentru Platforma Evaluare Riscuri
"""
from django.contrib import admin
from .models import (
    Company, CommitteeMember, RiskComponent, RiskType, MeasureType,
    RiskMatrix, Workplace, RiskFactor, Measure, Checklist, ChecklistItem, Report
)


class CommitteeMemberInline(admin.TabularInline):
    model = CommitteeMember
    extra = 1


class WorkplaceInline(admin.TabularInline):
    model = Workplace
    extra = 0
    show_change_link = True
    fields = ['title', 'location', 'workers_count', 'hours_per_day']


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'caen_code', 'workplace_count', 'global_risk', 'created_at']
    search_fields = ['name', 'caen_code', 'cui']
    inlines = [CommitteeMemberInline, WorkplaceInline]
    
    def workplace_count(self, obj):
        return obj.workplaces.count()
    workplace_count.short_description = 'Nr. posturi'
    
    def global_risk(self, obj):
        return obj.get_global_risk()
    global_risk.short_description = 'Risc global'


class RiskTypeInline(admin.TabularInline):
    model = RiskType
    extra = 1


@admin.register(RiskComponent)
class RiskComponentAdmin(admin.ModelAdmin):
    list_display = ['name', 'order', 'risk_type_count']
    inlines = [RiskTypeInline]
    ordering = ['order']
    
    def risk_type_count(self, obj):
        return obj.risk_types.count()
    risk_type_count.short_description = 'Nr. tipuri risc'


@admin.register(RiskType)
class RiskTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'component']
    list_filter = ['component']
    search_fields = ['name']


@admin.register(MeasureType)
class MeasureTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']


@admin.register(RiskMatrix)
class RiskMatrixAdmin(admin.ModelAdmin):
    list_display = ['severity', 'probability', 'risk_value']
    list_filter = ['severity', 'probability', 'risk_value']
    ordering = ['severity', 'probability']


class RiskFactorInline(admin.TabularInline):
    model = RiskFactor
    extra = 0
    fields = ['order_index', 'component', 'risk_type', 'description', 'severity', 'probability', 'risk_value']
    readonly_fields = ['risk_value']


class MeasureInline(admin.TabularInline):
    model = Measure
    extra = 1


@admin.register(Workplace)
class WorkplaceAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'location', 'workers_count', 'risk_count', 'global_risk']
    list_filter = ['company']
    search_fields = ['title', 'location']
    inlines = [RiskFactorInline]
    
    fieldsets = (
        (None, {
            'fields': ('company', 'title', 'location', 'code', 'sector')
        }),
        ('Personal expus', {
            'fields': ('workers_count', 'hours_per_day')
        }),
        ('Descrieri', {
            'fields': ('environment_description', 'tasks_description', 'equipment_description', 'worker_description'),
            'classes': ('collapse',)
        }),
    )
    
    def risk_count(self, obj):
        return obj.risk_factors.count()
    risk_count.short_description = 'Nr. factori'
    
    def global_risk(self, obj):
        return obj.get_global_risk()
    global_risk.short_description = 'Nivel global'


@admin.register(RiskFactor)
class RiskFactorAdmin(admin.ModelAdmin):
    list_display = ['order_index', 'workplace', 'component', 'risk_type', 'severity', 'probability', 'risk_value']
    list_filter = ['workplace__company', 'component', 'risk_type', 'risk_value']
    search_fields = ['description']
    readonly_fields = ['risk_value', 'order_index']
    inlines = [MeasureInline]


@admin.register(Measure)
class MeasureAdmin(admin.ModelAdmin):
    list_display = ['description_short', 'risk_factor', 'measure_type', 'status']
    list_filter = ['measure_type', 'status']
    search_fields = ['description']
    
    def description_short(self, obj):
        return obj.description[:50] + '...' if len(obj.description) > 50 else obj.description
    description_short.short_description = 'Descriere'


class ChecklistItemInline(admin.TabularInline):
    model = ChecklistItem
    extra = 1


@admin.register(Checklist)
class ChecklistAdmin(admin.ModelAdmin):
    list_display = ['name', 'item_count', 'created_by', 'created_at']
    inlines = [ChecklistItemInline]
    
    def item_count(self, obj):
        return obj.items.count()
    item_count.short_description = 'Nr. elemente'


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'company', 'workplace', 'global_risk', 'version', 'created_at']
    list_filter = ['company', 'report_type']
    readonly_fields = ['created_at']

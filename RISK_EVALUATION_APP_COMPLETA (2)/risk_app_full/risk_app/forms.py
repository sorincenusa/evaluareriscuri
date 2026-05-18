"""
Formulare pentru Platforma Evaluare Riscuri SSM
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import (
    Company, CommitteeMember, Workplace, RiskFactor, Measure,
    RiskComponent, RiskType, MeasureType, Checklist, ChecklistItem, MeasureSuggestion
)


class CustomUserCreationForm(UserCreationForm):
    """Formular înregistrare utilizator"""
    email = forms.EmailField(required=True, label='Email')
    first_name = forms.CharField(max_length=30, required=True, label='Prenume')
    last_name = forms.CharField(max_length=30, required=True, label='Nume')

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500'


class CustomAuthenticationForm(AuthenticationForm):
    """Formular autentificare"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500'


class CompanyForm(forms.ModelForm):
    """Formular companie"""
    class Meta:
        model = Company
        fields = ['name', 'caen_code', 'cui', 'reg_com', 'address', 'description']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 2}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500'


class CommitteeMemberForm(forms.ModelForm):
    """Formular membru comisie"""
    class Meta:
        model = CommitteeMember
        fields = ['name', 'role', 'qualification']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500'


CommitteeMemberFormSet = forms.inlineformset_factory(
    Company, CommitteeMember,
    form=CommitteeMemberForm,
    extra=3,
    can_delete=True
)


class WorkplaceForm(forms.ModelForm):
    """Formular loc de muncă"""
    class Meta:
        model = Workplace
        fields = [
            'title', 'location', 'workers_count', 'hours_per_day', 
            'sector', 'code', 'environment_description', 'tasks_description',
            'equipment_description', 'worker_description'
        ]
        widgets = {
            'environment_description': forms.Textarea(attrs={'rows': 3}),
            'tasks_description': forms.Textarea(attrs={'rows': 3}),
            'equipment_description': forms.Textarea(attrs={'rows': 3}),
            'worker_description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500'


class RiskFactorForm(forms.ModelForm):
    """Formular factor de risc cu risc rezidual"""
    
    severity = forms.ChoiceField(
        choices=[(i, str(i)) for i in range(1, 8)],
        widget=forms.RadioSelect(attrs={'class': 'risk-button-group'}),
        label='Gravitate Inițială (G)'
    )
    probability = forms.ChoiceField(
        choices=[(i, str(i)) for i in range(1, 8)],
        widget=forms.RadioSelect(attrs={'class': 'risk-button-group'}),
        label='Probabilitate Inițială (P)'
    )
    residual_severity = forms.ChoiceField(
        choices=[(i, str(i)) for i in range(1, 8)],
        widget=forms.RadioSelect(attrs={'class': 'risk-button-group'}),
        label='Gravitate Reziduală (GR)',
        required=False
    )
    residual_probability = forms.ChoiceField(
        choices=[(i, str(i)) for i in range(1, 8)],
        widget=forms.RadioSelect(attrs={'class': 'risk-button-group'}),
        label='Probabilitate Reziduală (PR)',
        required=False
    )
    
    class Meta:
        model = RiskFactor
        fields = ['component', 'risk_type', 'description', 'severity', 'probability',
                  'residual_severity', 'residual_probability']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.fields['component'].widget.attrs['class'] = 'mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500'
        self.fields['risk_type'].widget.attrs['class'] = 'mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500'
        self.fields['description'].widget.attrs['class'] = 'mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500'
        
        if 'component' in self.data:
            try:
                component_id = int(self.data.get('component'))
                self.fields['risk_type'].queryset = RiskType.objects.filter(component_id=component_id)
            except (ValueError, TypeError):
                pass
        elif self.instance.pk and self.instance.component_id:
            self.fields['risk_type'].queryset = RiskType.objects.filter(component_id=self.instance.component_id)
        
        if self.instance.pk:
            self.initial['severity'] = str(self.instance.severity)
            self.initial['probability'] = str(self.instance.probability)
            if self.instance.residual_severity:
                self.initial['residual_severity'] = str(self.instance.residual_severity)
            if self.instance.residual_probability:
                self.initial['residual_probability'] = str(self.instance.residual_probability)

    def clean_severity(self):
        return int(self.cleaned_data['severity'])
    
    def clean_probability(self):
        return int(self.cleaned_data['probability'])
    
    def clean_residual_severity(self):
        value = self.cleaned_data.get('residual_severity')
        if value:
            return int(value)
        return None
    
    def clean_residual_probability(self):
        value = self.cleaned_data.get('residual_probability')
        if value:
            return int(value)
        return None


class MeasureForm(forms.ModelForm):
    """Formular măsură"""
    class Meta:
        model = Measure
        fields = ['description', 'measure_type', 'responsible']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Descrierea măsurii de prevenire...'}),
            'responsible': forms.TextInput(attrs={'placeholder': 'Responsabil implementare'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500'
        
        self.fields['measure_type'].required = False
        self.fields['measure_type'].empty_label = '-- Selectează --'


MeasureFormSet = forms.inlineformset_factory(
    RiskFactor, Measure,
    form=MeasureForm,
    extra=3,
    can_delete=True
)


class ChecklistForm(forms.ModelForm):
    """Formular listă verificare"""
    class Meta:
        model = Checklist
        fields = ['name', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500'


class ChecklistItemForm(forms.ModelForm):
    """Formular element listă"""
    class Meta:
        model = ChecklistItem
        fields = ['component', 'risk_type', 'description', 'default_severity', 'default_probability']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500'


class ImportChecklistForm(forms.Form):
    """Formular pentru importul unei liste de verificare într-un post"""
    checklist = forms.ModelChoiceField(
        queryset=Checklist.objects.all(),
        label='Selectează lista de verificare',
        empty_label='-- Alege o listă --'
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['checklist'].widget.attrs['class'] = 'mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500'

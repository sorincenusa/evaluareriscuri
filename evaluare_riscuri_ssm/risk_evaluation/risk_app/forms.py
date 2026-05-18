"""
Formulare pentru Platforma Evaluare Riscuri SSM
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import (
    Company, CommitteeMember, Workplace, RiskFactor, Measure,
    RiskComponent, RiskType, MeasureType, Checklist, ChecklistItem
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
    """Formular factor de risc"""
    class Meta:
        model = RiskFactor
        fields = ['component', 'risk_type', 'description', 'severity', 'probability']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'severity': forms.Select(choices=[
                (1, '1 - Incapacitate de muncă < 3 zile'),
                (2, '2 - Incapacitate 3-45 zile (tratament medical)'),
                (3, '3 - Incapacitate 45-180 zile (spitalizare)'),
                (4, '4 - Consecințe mari (invaliditate gradul III)'),
                (5, '5 - Consecințe grave (invaliditate gradul II)'),
                (6, '6 - Consecințe foarte grave (invaliditate gradul I)'),
                (7, '7 - Consecințe maxime (deces)'),
            ]),
            'probability': forms.Select(choices=[
                (1, '1 - Extrem de rar'),
                (2, '2 - Foarte rar'),
                (3, '3 - Rar'),
                (4, '4 - Puțin frecvente'),
                (5, '5 - Frecvente'),
                (6, '6 - Foarte frecvente'),
                (7, '7 - Permanent'),
            ]),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500'
        
        # Filtrează tipurile de risc doar pentru componentele disponibile
        if 'component' in self.data:
            try:
                component_id = int(self.data.get('component'))
                self.fields['risk_type'].queryset = RiskType.objects.filter(component_id=component_id)
            except (ValueError, TypeError):
                pass
        elif self.instance.pk:
            self.fields['risk_type'].queryset = self.instance.component.risk_types.all()


class MeasureForm(forms.ModelForm):
    """Formular măsură"""
    class Meta:
        model = Measure
        fields = ['measure_type', 'description', 'status', 'responsible', 'due_date']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 2}),
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500'


MeasureFormSet = forms.inlineformset_factory(
    RiskFactor, Measure,
    form=MeasureForm,
    extra=1,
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

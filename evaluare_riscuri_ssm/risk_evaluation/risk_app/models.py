"""
Modele pentru Platforma Evaluare Riscuri SSM
Conform metodologiei INCDPM București
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Company(models.Model):
    """Companie/Societate evaluată"""
    name = models.CharField('Denumire societate', max_length=255)
    caen_code = models.CharField('Cod CAEN', max_length=10, blank=True)
    cui = models.CharField('CUI', max_length=20, blank=True)
    reg_com = models.CharField('Nr. Reg. Comerțului', max_length=50, blank=True)
    address = models.TextField('Adresă sediu', blank=True)
    description = models.TextField('Descriere activitate', blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='companies')
    created_at = models.DateTimeField('Data creare', auto_now_add=True)
    updated_at = models.DateTimeField('Data actualizare', auto_now=True)

    class Meta:
        verbose_name = 'Companie'
        verbose_name_plural = 'Companii'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_global_risk(self):
        """Calculează nivelul global de risc pentru întreaga companie"""
        all_risk_values = []
        for workplace in self.workplaces.all():
            factors = workplace.risk_factors.all()
            all_risk_values.extend([f.risk_value for f in factors])
        
        if not all_risk_values:
            return 0
        
        return self._calculate_ngr(all_risk_values)

    def _calculate_ngr(self, risk_values):
        """Formula INCDPM: NGR = Σ(Ni × i²) / Σ(Ni × i)"""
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


class CommitteeMember(models.Model):
    """Membru comisie evaluare"""
    ROLE_CHOICES = [
        ('evaluator', 'Evaluator riscuri'),
        ('medic', 'Medic medicina muncii'),
        ('coordonator', 'Coordonator comisie'),
    ]
    
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='committee_members')
    name = models.CharField('Nume și prenume', max_length=255)
    role = models.CharField('Funcție', max_length=50, choices=ROLE_CHOICES)
    qualification = models.CharField('Calificare/Atestare', max_length=255, blank=True,
                                    help_text='Ex: absolvent curs postuniversitar evaluator riscuri')
    
    class Meta:
        verbose_name = 'Membru comisie'
        verbose_name_plural = 'Membri comisie'

    def __str__(self):
        return f"{self.name} - {self.get_role_display()}"


class RiskComponent(models.Model):
    """Componenta sistemului de muncă (Nomenclator)"""
    name = models.CharField('Denumire componentă', max_length=100, unique=True)
    description = models.TextField('Descriere', blank=True)
    order = models.IntegerField('Ordine afișare', default=0)

    class Meta:
        verbose_name = 'Componentă sistem muncă'
        verbose_name_plural = 'Componente sistem muncă'
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class RiskType(models.Model):
    """Tip de risc (dependent de componentă)"""
    component = models.ForeignKey(RiskComponent, on_delete=models.CASCADE, related_name='risk_types')
    name = models.CharField('Denumire tip risc', max_length=150)
    description = models.TextField('Descriere', blank=True)

    class Meta:
        verbose_name = 'Tip risc'
        verbose_name_plural = 'Tipuri risc'
        ordering = ['component', 'name']
        unique_together = ['component', 'name']

    def __str__(self):
        return f"{self.component.name} → {self.name}"


class MeasureType(models.Model):
    """Tip măsură de prevenire (Nomenclator)"""
    name = models.CharField('Denumire tip măsură', max_length=100, unique=True)
    description = models.TextField('Descriere', blank=True)

    class Meta:
        verbose_name = 'Tip măsură'
        verbose_name_plural = 'Tipuri măsuri'
        ordering = ['name']

    def __str__(self):
        return self.name


class RiskMatrix(models.Model):
    """
    Matricea de risc INCDPM
    Mapează (Gravitate, Probabilitate) → Valoare Risc
    """
    severity = models.IntegerField(
        'Gravitate (G)',
        validators=[MinValueValidator(1), MaxValueValidator(7)]
    )
    probability = models.IntegerField(
        'Probabilitate (P)',
        validators=[MinValueValidator(1), MaxValueValidator(7)]
    )
    risk_value = models.IntegerField(
        'Valoare Risc (R)',
        validators=[MinValueValidator(1), MaxValueValidator(7)]
    )

    class Meta:
        verbose_name = 'Valoare matrice risc'
        verbose_name_plural = 'Matrice risc'
        unique_together = ['severity', 'probability']
        ordering = ['severity', 'probability']

    def __str__(self):
        return f"G{self.severity} × P{self.probability} = R{self.risk_value}"

    @classmethod
    def get_risk_value(cls, severity, probability):
        """Obține valoarea de risc din matrice"""
        try:
            entry = cls.objects.get(severity=severity, probability=probability)
            return entry.risk_value
        except cls.DoesNotExist:
            # Fallback: calculează manual (nu e exact conform INCDPM)
            return min(7, max(1, round((severity + probability) / 2)))


class Workplace(models.Model):
    """Post/Loc de muncă"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='workplaces')
    title = models.CharField('Denumire post', max_length=255)
    location = models.CharField('Locație/Punct de lucru', max_length=255, blank=True)
    workers_count = models.PositiveIntegerField('Număr lucrători expuși', default=1)
    hours_per_day = models.PositiveIntegerField('Ore expunere/zi', default=8)
    sector = models.CharField('Sector/Departament', max_length=255, blank=True)
    code = models.CharField('Cod post', max_length=50, blank=True)
    
    # Descrieri detaliate ale locului de muncă
    environment_description = models.TextField('Descriere mediu de muncă', blank=True,
        help_text='Spațiul de lucru, atmosferă, zgomot, iluminat, temperatură etc.')
    tasks_description = models.TextField('Descriere sarcini de muncă', blank=True,
        help_text='Conținutul sarcinii, efortul fizic/mental, poziții de lucru etc.')
    equipment_description = models.TextField('Descriere mijloace de producție', blank=True,
        help_text='Utilaje, echipamente, scule, materiale utilizate etc.')
    worker_description = models.TextField('Descriere executant', blank=True,
        help_text='Pregătire, comportament, igienă personală etc.')
    
    created_at = models.DateTimeField('Data creare', auto_now_add=True)
    updated_at = models.DateTimeField('Data actualizare', auto_now=True)

    class Meta:
        verbose_name = 'Loc de muncă'
        verbose_name_plural = 'Locuri de muncă'
        ordering = ['company', 'title']

    def __str__(self):
        return f"{self.location} - {self.title}" if self.location else self.title

    def get_global_risk(self):
        """Calculează nivelul global de risc pentru acest post"""
        risk_values = list(self.risk_factors.values_list('risk_value', flat=True))
        if not risk_values:
            return 0
        
        # Formula INCDPM: NGR = Σ(Ni × i²) / Σ(Ni × i)
        distribution = {}
        for val in risk_values:
            distribution[val] = distribution.get(val, 0) + 1
        
        numerator = sum(count * (level ** 2) for level, count in distribution.items())
        denominator = sum(count * level for level, count in distribution.items())
        
        if denominator == 0:
            return 0
        
        return round(numerator / denominator, 2)

    def get_risk_distribution(self):
        """Returnează distribuția factorilor pe niveluri de risc"""
        distribution = {i: 0 for i in range(1, 8)}
        for factor in self.risk_factors.all():
            distribution[factor.risk_value] = distribution.get(factor.risk_value, 0) + 1
        return distribution

    def get_component_distribution(self):
        """Returnează distribuția riscurilor pe componente"""
        distribution = {}
        total = 0
        for factor in self.risk_factors.all():
            comp_name = factor.component.name
            distribution[comp_name] = distribution.get(comp_name, 0) + factor.risk_value
            total += factor.risk_value
        
        # Convertește în procente
        if total > 0:
            for comp in distribution:
                distribution[comp] = round(distribution[comp] / total * 100, 2)
        
        return distribution


class RiskFactor(models.Model):
    """Factor de risc identificat"""
    workplace = models.ForeignKey(Workplace, on_delete=models.CASCADE, related_name='risk_factors')
    component = models.ForeignKey(RiskComponent, on_delete=models.PROTECT, verbose_name='Componentă')
    risk_type = models.ForeignKey(RiskType, on_delete=models.PROTECT, verbose_name='Tip risc')
    description = models.TextField('Enunț factor de risc')
    
    severity = models.IntegerField(
        'Gravitate (G)',
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        help_text='1=Incapacitate <3 zile ... 7=Deces'
    )
    probability = models.IntegerField(
        'Probabilitate (P)',
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        help_text='1=Extrem de rar ... 7=Permanent'
    )
    risk_value = models.IntegerField(
        'Nivel risc (R)',
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        editable=False,
        default=1
    )
    
    order_index = models.IntegerField('Index F', default=0, 
        help_text='Index pentru legendă (F1, F2, ...)')
    
    created_at = models.DateTimeField('Data creare', auto_now_add=True)
    updated_at = models.DateTimeField('Data actualizare', auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Factor de risc'
        verbose_name_plural = 'Factori de risc'
        ordering = ['workplace', 'order_index']

    def __str__(self):
        return f"F{self.order_index}: {self.description[:50]}..."

    def save(self, *args, **kwargs):
        # Calculează valoarea de risc din matrice
        self.risk_value = RiskMatrix.get_risk_value(self.severity, self.probability)
        
        # Auto-increment order_index dacă e nou
        if not self.pk:
            max_index = RiskFactor.objects.filter(
                workplace=self.workplace
            ).aggregate(models.Max('order_index'))['order_index__max'] or 0
            self.order_index = max_index + 1
        
        super().save(*args, **kwargs)

    def get_severity_text(self):
        """Returnează descrierea textuală a gravității"""
        SEVERITY_TEXTS = {
            1: 'Incapacitate de muncă < 3 zile',
            2: 'Incapacitate 3-45 zile (tratament medical)',
            3: 'Incapacitate 45-180 zile (spitalizare)',
            4: 'Consecințe mari (invaliditate gradul III)',
            5: 'Consecințe grave (invaliditate gradul II)',
            6: 'Consecințe foarte grave (invaliditate gradul I)',
            7: 'Consecințe maxime (deces)',
        }
        return SEVERITY_TEXTS.get(self.severity, '')

    def get_probability_text(self):
        """Returnează descrierea textuală a probabilității"""
        PROBABILITY_TEXTS = {
            1: 'Extrem de rar',
            2: 'Foarte rar',
            3: 'Rar',
            4: 'Puțin frecvente',
            5: 'Frecvente',
            6: 'Foarte frecvente',
            7: 'Permanent',
        }
        return PROBABILITY_TEXTS.get(self.probability, '')


class Measure(models.Model):
    """Măsură de prevenire/protecție"""
    STATUS_CHOICES = [
        ('proposed', 'Propusă'),
        ('implemented', 'Implementată'),
        ('verified', 'Verificată'),
    ]
    
    risk_factor = models.ForeignKey(RiskFactor, on_delete=models.CASCADE, related_name='measures')
    measure_type = models.ForeignKey(MeasureType, on_delete=models.PROTECT, verbose_name='Tip măsură')
    description = models.TextField('Descriere măsură')
    status = models.CharField('Status', max_length=20, choices=STATUS_CHOICES, default='proposed')
    responsible = models.CharField('Responsabil', max_length=255, blank=True)
    due_date = models.DateField('Termen', null=True, blank=True)
    
    created_at = models.DateTimeField('Data creare', auto_now_add=True)
    updated_at = models.DateTimeField('Data actualizare', auto_now=True)

    class Meta:
        verbose_name = 'Măsură'
        verbose_name_plural = 'Măsuri'
        ordering = ['risk_factor', 'measure_type']

    def __str__(self):
        return f"{self.measure_type.name}: {self.description[:50]}..."


class Checklist(models.Model):
    """Listă de verificare (template reutilizabil)"""
    name = models.CharField('Denumire listă', max_length=255)
    description = models.TextField('Descriere', blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField('Data creare', auto_now_add=True)

    class Meta:
        verbose_name = 'Listă verificare'
        verbose_name_plural = 'Liste verificare'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.items.count()} riscuri)"


class ChecklistItem(models.Model):
    """Element din listă de verificare (factor de risc template)"""
    checklist = models.ForeignKey(Checklist, on_delete=models.CASCADE, related_name='items')
    component = models.ForeignKey(RiskComponent, on_delete=models.PROTECT)
    risk_type = models.ForeignKey(RiskType, on_delete=models.PROTECT)
    description = models.TextField('Enunț factor de risc')
    default_severity = models.IntegerField('Gravitate implicită', default=3,
        validators=[MinValueValidator(1), MaxValueValidator(7)])
    default_probability = models.IntegerField('Probabilitate implicită', default=3,
        validators=[MinValueValidator(1), MaxValueValidator(7)])

    class Meta:
        verbose_name = 'Element listă'
        verbose_name_plural = 'Elemente listă'

    def __str__(self):
        return self.description[:50]


class Report(models.Model):
    """Raport generat"""
    TYPE_CHOICES = [
        ('workplace', 'Per loc de muncă'),
        ('company', 'Per companie'),
    ]
    
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='reports')
    workplace = models.ForeignKey(Workplace, on_delete=models.CASCADE, null=True, blank=True, related_name='reports')
    report_type = models.CharField('Tip raport', max_length=20, choices=TYPE_CHOICES)
    global_risk = models.DecimalField('Nivel global risc', max_digits=4, decimal_places=2, null=True)
    pdf_file = models.FileField('Fișier PDF', upload_to='reports/', null=True, blank=True)
    version = models.IntegerField('Versiune', default=1)
    
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField('Data generare', auto_now_add=True)

    class Meta:
        verbose_name = 'Raport'
        verbose_name_plural = 'Rapoarte'
        ordering = ['-created_at']

    def __str__(self):
        if self.workplace:
            return f"Raport {self.workplace.title} v{self.version}"
        return f"Raport {self.company.name} v{self.version}"

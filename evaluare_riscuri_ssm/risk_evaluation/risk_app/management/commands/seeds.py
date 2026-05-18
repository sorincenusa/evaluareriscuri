"""
Comandă Django pentru popularea bazei de date cu nomenclatoare și date demo.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from risk_app.models import (
    RiskComponent, RiskType, MeasureType, RiskMatrix,
    Company, CommitteeMember, Workplace, RiskFactor, Measure
)


class Command(BaseCommand):
    help = 'Populează baza de date cu nomenclatoare și date demo'

    def handle(self, *args, **options):
        self.stdout.write('Populare nomenclatoare și date demo...')
        
        # 1. Creează componente
        self.stdout.write('  → Componente sistem muncă...')
        components_data = [
            {'name': 'Executant', 'order': 1},
            {'name': 'Sarcini de muncă', 'order': 2},
            {'name': 'Mijloace de producție', 'order': 3},
            {'name': 'Mediul de muncă', 'order': 4},
        ]
        components = {}
        for cd in components_data:
            comp, _ = RiskComponent.objects.get_or_create(
                name=cd['name'],
                defaults={'order': cd['order']}
            )
            components[cd['name']] = comp
        
        # 2. Creează tipuri de risc
        self.stdout.write('  → Tipuri de risc...')
        risk_types_data = {
            'Executant': ['Acțiuni greșite', 'Omisiuni'],
            'Sarcini de muncă': [
                'Conținut necorespunzător al sarcinii în raport cu cerințele de securitate',
                'Sarcina sub/supradimensionată în raport cu capacitatea executantului'
            ],
            'Mijloace de producție': [
                'Factori de risc electric',
                'Factori de risc mecanic',
                'Factori de risc termic'
            ],
            'Mediul de muncă': [
                'Caracterul special al mediului',
                'Factori de risc biologic',
                'Factori de risc chimic',
                'Factori de risc fizic'
            ],
        }
        for comp_name, types in risk_types_data.items():
            comp = components[comp_name]
            for type_name in types:
                RiskType.objects.get_or_create(
                    component=comp,
                    name=type_name
                )
        
        # 3. Creează tipuri de măsuri
        self.stdout.write('  → Tipuri de măsuri...')
        measure_types = ['Tehnice', 'Organizatorice', 'Igienico-Sanitare', 'Altele']
        for mt in measure_types:
            MeasureType.objects.get_or_create(name=mt)
        
        # 4. Creează matricea de risc INCDPM (7x7)
        self.stdout.write('  → Matrice de risc INCDPM...')
        # Matricea oficială INCDPM
        matrix = [
            # G\P  1  2  3  4  5  6  7
            [1,   1, 1, 1, 1, 1, 1, 2],  # G=1
            [2,   1, 2, 2, 2, 3, 3, 3],  # G=2
            [3,   2, 2, 3, 3, 4, 4, 4],  # G=3
            [4,   2, 3, 4, 4, 5, 5, 5],  # G=4
            [5,   3, 4, 4, 5, 5, 6, 6],  # G=5
            [6,   3, 4, 5, 6, 6, 7, 7],  # G=6
            [7,   3, 4, 5, 6, 7, 7, 7],  # G=7
        ]
        
        for row in matrix:
            severity = row[0]
            for probability, risk_value in enumerate(row[1:], 1):
                RiskMatrix.objects.update_or_create(
                    severity=severity,
                    probability=probability,
                    defaults={'risk_value': risk_value}
                )
        
        # 5. Creează utilizator demo
        self.stdout.write('  → Utilizator demo...')
        demo_user, created = User.objects.get_or_create(
            username='demo',
            defaults={
                'email': 'demo@example.com',
                'first_name': 'Utilizator',
                'last_name': 'Demo'
            }
        )
        if created:
            demo_user.set_password('demo123')
            demo_user.save()
        
        # 6. Creează companie demo
        self.stdout.write('  → Companie demo...')
        company, _ = Company.objects.get_or_create(
            name='S.C. DEMO CONSTRUCT S.R.L.',
            created_by=demo_user,
            defaults={
                'caen_code': '4120',
                'cui': 'RO12345678',
                'reg_com': 'J40/1234/2020',
                'address': 'Str. Exemplu nr. 10, București',
                'description': 'Companie de construcții civile și industriale.'
            }
        )
        
        # 7. Creează membri comisie
        self.stdout.write('  → Membri comisie...')
        CommitteeMember.objects.get_or_create(
            company=company,
            name='Ion Popescu',
            defaults={
                'role': 'evaluator',
                'qualification': 'absolvent curs postuniversitar evaluator riscuri'
            }
        )
        CommitteeMember.objects.get_or_create(
            company=company,
            name='Maria Ionescu',
            defaults={
                'role': 'evaluator',
                'qualification': 'absolvent curs postuniversitar evaluator riscuri'
            }
        )
        CommitteeMember.objects.get_or_create(
            company=company,
            name='Dr. Gheorghe Vasilescu',
            defaults={
                'role': 'medic',
                'qualification': 'medic medicina muncii'
            }
        )
        
        # 8. Creează posturi demo
        self.stdout.write('  → Posturi de lucru demo...')
        
        # Post 1: Lăcătuș mecanic
        workplace1, _ = Workplace.objects.get_or_create(
            company=company,
            title='Lăcătuș mecanic',
            defaults={
                'location': 'Atelier mecanic - Hala A',
                'workers_count': 3,
                'hours_per_day': 8,
                'sector': 'Producție',
                'environment_description': 'Atelier de prelucrări mecanice cu iluminat artificial și natural. Nivel de zgomot moderat. Temperatură controlată.',
                'tasks_description': 'Confecționare și montare structuri metalice, reparații utilaje, sudură.',
                'equipment_description': 'Polizor unghiular, mașină de găurit, aparat sudură, scule de mână.',
                'worker_description': 'Personal calificat, instruire SSM efectuată.'
            }
        )
        
        # Post 2: Operator stație betoane  
        workplace2, _ = Workplace.objects.get_or_create(
            company=company,
            title='Operator stație betoane',
            defaults={
                'location': 'Stație betoane - Punct de lucru Nord',
                'workers_count': 2,
                'hours_per_day': 12,
                'sector': 'Producție',
                'environment_description': 'Stație de preparare betoane în aer liber. Expunere la praf, zgomot ridicat de la utilaje.',
                'tasks_description': 'Operare stație de betoane, monitorizare proces, controlul calității.',
                'equipment_description': 'Stație automată de betoane, benzi transportoare, silozuri.',
                'worker_description': 'Personal instruit pentru operare utilaje.'
            }
        )
        
        # 9. Creează factori de risc pentru Post 1
        self.stdout.write('  → Factori de risc demo...')
        
        # Obține tipurile de risc
        tip_mecanic = RiskType.objects.get(name='Factori de risc mecanic')
        tip_electric = RiskType.objects.get(name='Factori de risc electric')
        tip_termic = RiskType.objects.get(name='Factori de risc termic')
        tip_actiuni = RiskType.objects.get(name='Acțiuni greșite')
        tip_fizic = RiskType.objects.get(name='Factori de risc fizic')
        tip_chimic = RiskType.objects.get(name='Factori de risc chimic')
        
        # Obține tipuri măsuri
        mt_tehnic = MeasureType.objects.get(name='Tehnice')
        mt_org = MeasureType.objects.get(name='Organizatorice')
        
        factors_wp1 = [
            {
                'component': components['Mijloace de producție'],
                'risk_type': tip_mecanic,
                'description': 'Lovire, prindere, antrenare de către organele în mișcare ale mașinilor unelte (polizor, mașină de găurit).',
                'severity': 5,
                'probability': 3,
                'measures': ['Montarea aparătorilor de protecție', 'Verificarea periodică a echipamentelor']
            },
            {
                'component': components['Mijloace de producție'],
                'risk_type': tip_electric,
                'description': 'Electrocutare prin atingere directă sau indirectă la echipamentele electrice.',
                'severity': 7,
                'probability': 2,
                'measures': ['Verificarea periodică PRAM', 'Legare la pământ echipamente']
            },
            {
                'component': components['Mijloace de producție'],
                'risk_type': tip_termic,
                'description': 'Arsuri prin contact cu suprafețe fierbinți (piese în urma sudării sau tăierii).',
                'severity': 4,
                'probability': 4,
                'measures': ['Purtare mănuși de protecție termică', 'Marcare zone fierbinți']
            },
            {
                'component': components['Mediul de muncă'],
                'risk_type': tip_fizic,
                'description': 'Expunere la zgomot peste limitele admise în timpul funcționării utilajelor.',
                'severity': 3,
                'probability': 5,
                'measures': ['Purtare antifoane', 'Limitarea timpului de expunere']
            },
            {
                'component': components['Executant'],
                'risk_type': tip_actiuni,
                'description': 'Neutilizarea echipamentului individual de protecție.',
                'severity': 4,
                'probability': 3,
                'measures': ['Instruire periodică', 'Control zilnic EIP']
            },
        ]
        
        for i, fd in enumerate(factors_wp1, 1):
            factor, created = RiskFactor.objects.get_or_create(
                workplace=workplace1,
                description=fd['description'],
                defaults={
                    'component': fd['component'],
                    'risk_type': fd['risk_type'],
                    'severity': fd['severity'],
                    'probability': fd['probability'],
                    'order_index': i,
                    'created_by': demo_user
                }
            )
            
            if created:
                for measure_text in fd.get('measures', []):
                    Measure.objects.create(
                        risk_factor=factor,
                        measure_type=mt_tehnic if 'echipament' in measure_text.lower() or 'verificare' in measure_text.lower() else mt_org,
                        description=measure_text,
                        status='proposed'
                    )
        
        # Factori pentru post 2
        factors_wp2 = [
            {
                'component': components['Mediul de muncă'],
                'risk_type': tip_chimic,
                'description': 'Expunere la pulberi de ciment în timpul preparării betonului.',
                'severity': 4,
                'probability': 5,
                'measures': ['Purtare mască de protecție FFP2', 'Sistem de aspirație praf']
            },
            {
                'component': components['Mijloace de producție'],
                'risk_type': tip_mecanic,
                'description': 'Cădere de materiale de pe benzile transportoare.',
                'severity': 5,
                'probability': 3,
                'measures': ['Aparători laterale benzi', 'Interzicere acces în zonă în timpul funcționării']
            },
            {
                'component': components['Mediul de muncă'],
                'risk_type': tip_fizic,
                'description': 'Zgomot ridicat de la funcționarea stației de betoane.',
                'severity': 3,
                'probability': 6,
                'measures': ['Antifoane obligatorii', 'Cabină insonorizată']
            },
        ]
        
        for i, fd in enumerate(factors_wp2, 1):
            factor, created = RiskFactor.objects.get_or_create(
                workplace=workplace2,
                description=fd['description'],
                defaults={
                    'component': fd['component'],
                    'risk_type': fd['risk_type'],
                    'severity': fd['severity'],
                    'probability': fd['probability'],
                    'order_index': i,
                    'created_by': demo_user
                }
            )
            
            if created:
                for measure_text in fd.get('measures', []):
                    Measure.objects.create(
                        risk_factor=factor,
                        measure_type=mt_tehnic,
                        description=measure_text,
                        status='proposed'
                    )
        
        self.stdout.write(self.style.SUCCESS(
            '\n✓ Baza de date a fost populată cu succes!\n\n'
            'Date demo create:\n'
            f'  • Utilizator: demo / Parolă: demo123\n'
            f'  • 1 companie cu {company.committee_members.count()} membri comisie\n'
            f'  • {Workplace.objects.filter(company=company).count()} posturi de lucru\n'
            f'  • {RiskFactor.objects.filter(workplace__company=company).count()} factori de risc\n'
            f'  • Matrice INCDPM 7×7 cu {RiskMatrix.objects.count()} valori\n'
        ))

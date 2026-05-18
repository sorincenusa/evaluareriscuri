# Platformă Evaluare Riscuri SSM - Instalare Completă

## Structura aplicației

```
risk_evaluation/
├── manage.py
├── requirements.txt
├── risk_evaluation/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── risk_app/
    ├── __init__.py
    ├── apps.py
    ├── models.py
    ├── views.py
    ├── forms.py
    ├── urls.py
    ├── admin.py
    ├── pdf_generator.py
    ├── management/
    │   └── commands/
    │       └── seeds.py
    └── templates/
        ├── risk_app/
        │   ├── base.html
        │   ├── login.html
        │   ├── register.html
        │   ├── dashboard.html
        │   ├── company_*.html
        │   ├── workplace_*.html
        │   ├── risk_factor_*.html
        │   ├── checklist_*.html
        │   └── import/
        │       ├── dashboard.html
        │       ├── document.html
        │       ├── template.html
        │       ├── template_list.html
        │       ├── review.html
        │       └── ...
        └── pdf/
            ├── workplace_report.html
            └── company_report.html
```

## Instalare pe PythonAnywhere

### Pasul 1: Backup (dacă ai date existente)
```bash
cd ~/risk_evaluation
cp db.sqlite3 db.sqlite3.backup
```

### Pasul 2: Șterge folderul vechi și creează unul nou
```bash
cd ~
rm -rf risk_evaluation
mkdir risk_evaluation
cd risk_evaluation
```

### Pasul 3: Încarcă fișierele
Folosește interfața PythonAnywhere "Files" pentru a încărca toate fișierele din acest ZIP păstrând structura de foldere.

Sau folosește git/upload prin Bash console.

### Pasul 4: Instalează dependențele
```bash
pip install -r requirements.txt --user
```

Pentru funcția de import cu AI (opțional):
```bash
pip install PyPDF2 python-docx anthropic --user
```

### Pasul 5: Configurează settings.py
Editează `risk_evaluation/settings.py`:
- Schimbă `DEBUG = False` pentru producție
- Verifică `ALLOWED_HOSTS` să includă domeniul tău

### Pasul 6: Configurează wsgi.py
Editează `risk_evaluation/wsgi.py`:
- Schimbă path-ul la `/home/UTILIZATORUL_TAU/risk_evaluation`

### Pasul 7: Creează baza de date
```bash
cd ~/risk_evaluation
python manage.py migrate
```

### Pasul 8: Creează utilizator admin
```bash
python manage.py createsuperuser
```

### Pasul 9: Populează datele demo (opțional)
```bash
python manage.py seeds
```
Aceasta creează:
- Utilizator: demo / Parolă: demo123
- Nomenclatoare (componente, tipuri risc, tipuri măsuri)
- Matricea INCDPM 7×7
- 1 companie demo cu 2 posturi de lucru

### Pasul 10: Colectează fișierele statice
```bash
python manage.py collectstatic --noinput
```

### Pasul 11: Configurează Web App în PythonAnywhere
1. Mergi la tab-ul Web
2. Setează:
   - Source code: `/home/UTILIZATORUL_TAU/risk_evaluation`
   - Working directory: `/home/UTILIZATORUL_TAU/risk_evaluation`
   - WSGI configuration file: editează să arate spre wsgi.py
   - Static files:
     - URL: `/static/`
     - Directory: `/home/UTILIZATORUL_TAU/risk_evaluation/staticfiles`

### Pasul 12: Reload
Click pe butonul verde "Reload" în tab-ul Web.

## Funcționalități

### Core
- ✅ Gestionare companii și comisii de evaluare
- ✅ Definire posturi de lucru
- ✅ Identificare factori de risc pe 4 componente
- ✅ Evaluare cu risc inițial și rezidual
- ✅ Calcul NGR conform formulei INCDPM
- ✅ Măsuri de prevenire și protecție
- ✅ Generare rapoarte PDF

### Import
- ✅ Import document cu AI (PDF/DOCX/TXT)
- ✅ Import template-uri JSON/CSV
- ✅ Liste de verificare reutilizabile
- ✅ Istoric importuri

## Autentificare
După instalare, accesează:
- https://DOMENIUL_TAU.pythonanywhere.com/
- Login cu utilizatorul creat sau demo/demo123

## Support
Pentru probleme, verifică:
1. Error log în PythonAnywhere (tab Web)
2. Toate template-urile sunt în locul corect
3. Migrările au fost aplicate
4. DEBUG = True temporar pentru a vedea erorile

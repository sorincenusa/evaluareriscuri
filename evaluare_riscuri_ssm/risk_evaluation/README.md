# Evaluare Riscuri SSM - Aplicație Django

Platformă web pentru evaluarea riscurilor de accidentare și îmbolnăvire profesională la locul de muncă, conform metodologiei **INCDPM** (Institutul Național de Cercetare-Dezvoltare pentru Protecția Muncii București).

## 🎯 Caracteristici

- 🏢 **Gestionare companii** - CRUD complet pentru companii cu date juridice
- 👥 **Comisie de evaluare** - Definirea membrilor comisiei (evaluatori, medic medicina muncii)
- 💼 **Posturi de lucru** - Definirea și descrierea detaliată a posturilor evaluate
- ⚠️ **Factori de risc** - Identificare și evaluare pe 4 componente ale sistemului de muncă
- 📊 **Calcul automat** - Nivel de risc individual și global conform formulei INCDPM
- 📋 **Liste de verificare** - Template-uri reutilizabile de factori de risc
- 📄 **Raport PDF** - Generare automată conform structurii oficiale
- 🎨 **Interfață modernă** - Tailwind CSS + Alpine.js

## 🧮 Formula Nivel Global de Risc (INCDPM)

```
NGR = Σ(Ni × i²) / Σ(Ni × i)
```

Unde:
- `i` = nivelul de risc (1-7)
- `Ni` = numărul de factori cu acel nivel de risc

## 📊 Matricea de Risc INCDPM

Nivelul de risc se calculează pe baza combinației **Gravitate (G) × Probabilitate (P)**:

| G \ P | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|-------|---|---|---|---|---|---|---|
| **1** | 1 | 1 | 1 | 1 | 1 | 1 | 2 |
| **2** | 1 | 2 | 2 | 2 | 3 | 3 | 3 |
| **3** | 2 | 2 | 3 | 3 | 4 | 4 | 4 |
| **4** | 2 | 3 | 4 | 4 | 5 | 5 | 5 |
| **5** | 3 | 4 | 4 | 5 | 5 | 6 | 6 |
| **6** | 3 | 4 | 5 | 6 | 6 | 7 | 7 |
| **7** | 3 | 4 | 5 | 6 | 7 | 7 | 7 |

## 🔧 Tehnologii

- **Backend**: Django 4.2
- **Frontend**: Tailwind CSS (CDN), Alpine.js
- **PDF**: WeasyPrint
- **Bază de date**: SQLite (implicit), compatibil PostgreSQL/MySQL

## 📦 Instalare

### 1. Clonare și setup virtual environment

```bash
git clone <repo_url>
cd risk_evaluation
python -m venv venv
source venv/bin/activate  # Linux/Mac
# sau
venv\Scripts\activate  # Windows
```

### 2. Instalare dependențe

```bash
pip install -r requirements.txt
```

### 3. Dependențe sistem pentru WeasyPrint

**Ubuntu/Debian:**
```bash
sudo apt-get install libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 libffi-dev shared-mime-info
```

**macOS:**
```bash
brew install pango
```

**Windows:**
Consultați [documentația WeasyPrint](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#windows)

### 4. Migrări bază de date

```bash
python manage.py migrate
```

### 5. Creare utilizator admin (opțional)

```bash
python manage.py createsuperuser
```

### 6. Populare date demo și nomenclatoare

```bash
python manage.py seeds
```

Aceasta va crea:
- ✅ Utilizator: `demo` / Parolă: `demo123`
- ✅ Nomenclatoare complete (componente, tipuri risc, tipuri măsuri)
- ✅ Matricea de risc INCDPM 7×7
- ✅ 1 companie de test cu membri comisie
- ✅ 2 posturi de lucru cu factori de risc

### 7. Rulare server

```bash
python manage.py runserver
```

Accesați: **http://127.0.0.1:8000**

## 📁 Structura proiectului

```
risk_evaluation/
├── manage.py
├── requirements.txt
├── README.md
├── risk_evaluation/
│   ├── settings.py      # Configurare Django
│   ├── urls.py          # Rutare principală
│   └── wsgi.py
└── risk_app/
    ├── models.py        # Modele: Company, Workplace, RiskFactor, etc.
    ├── views.py         # Logica aplicației
    ├── forms.py         # Formulare
    ├── urls.py          # Rutare URL-uri app
    ├── admin.py         # Configurare Django Admin
    ├── pdf_generator.py # Generator rapoarte PDF
    ├── templates/
    │   ├── risk_app/    # Template-uri HTML
    │   └── pdf/         # Template-uri raport PDF
    └── management/
        └── commands/
            └── seeds.py # Comandă populare date
```

## 🏗️ Componentele sistemului de muncă

Conform metodologiei INCDPM, factorii de risc sunt clasificați pe 4 componente:

1. **Executant** - comportament, acțiuni greșite, omisiuni
2. **Sarcini de muncă** - conținut, dimensionare
3. **Mijloace de producție** - factori mecanici, electrici, termici
4. **Mediul de muncă** - factori fizici, chimici, biologici

## 📈 Interpretare niveluri de risc

| Nivel | Interpretare | Acțiune necesară |
|-------|--------------|------------------|
| 1-2 | Risc acceptabil | Menținere în monitorizare |
| 3-4 | Risc mediu | Măsuri pe termen mediu |
| 5-7 | Risc ridicat | Măsuri urgente necesare |

## 🖨️ Raport PDF

Raportul generat include:
- Descrierea companiei și postului
- Fișa de evaluare (tabel complet cu factori)
- Calculul nivelului global de risc
- Distribuția pe componente (grafic)
- Legendă F1..Fn
- Fișa de măsuri propuse

## 🔐 Roluri utilizatori

- **Admin**: Gestionare nomenclatoare, matrice, utilizatori
- **Editor**: Posturi, riscuri, măsuri
- **Viewer**: Doar vizualizare și rapoarte

## 📜 Licență

Metodologia INCDPM este proprietatea **Institutului Național de Cercetare-Dezvoltare pentru Protecția Muncii București**.

## 📞 Contact

Pentru întrebări sau suport, contactați administratorul sistemului.

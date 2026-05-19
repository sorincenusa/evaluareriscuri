# Platformă Evaluare Riscuri SSM (Next.js + Supabase)

Aceasta este versiunea modernizată a platformei de evaluare a riscurilor SSM, migrată de la Django la un stack modern.

## 🚀 Tehnologii Utilizate

- **Frontend:** Next.js 15 (App Router), TypeScript, Tailwind CSS v4, Shadcn UI.
- **Backend/Database:** Supabase (PostgreSQL), Supabase Auth.
- **PDF:** `@react-pdf/renderer` pentru generare instantanee în browser.

## 🛠️ Instrucțiuni de Instalare

1. **Clonare repository:**
   ```bash
   git clone <url-repo>
   cd evaluareriscuri
   ```

2. **Instalare dependențe:**
   ```bash
   npm install
   ```

3. **Configurare Supabase:**
   - Creați un proiect nou pe [Supabase](https://supabase.com/).
   - Rulați conținutul fișierului `supabase_schema.sql` în SQL Editor-ul din Supabase Dashboard pentru a crea tabelele și matricea de risc.
   - Creați un fișier `.env.local` și adăugați cheile tale:
     ```env
     NEXT_PUBLIC_SUPABASE_URL=proiectul-tau.supabase.co
     NEXT_PUBLIC_SUPABASE_ANON_KEY=cheia-ta-anon-publica
     ```

4. **Rulare în dezvoltare:**
   ```bash
   npm run dev
   ```

## 📄 Funcționalități

- **Autentificare:** Sistem complet de login și înregistrare.
- **Gestiune Companii:** Adăugare și vizualizare detalii societate.
- **Evaluare Posturi:** Definirea posturilor de lucru și identificarea factorilor de risc.
- **Calcul NGR:** Calcul automat al Nivelului Global de Risc conform metodologiei INCDPM.
- **Rapoarte PDF:** Generare fișă de evaluare conform structurii oficiale.

## 📐 Metodologie

Calculul NGR folosește formula oficială:
`NGR = Σ(Ni × i²) / Σ(Ni × i)`
unde `i` este nivelul de risc (1-7) și `Ni` este numărul de factori cu acel nivel.

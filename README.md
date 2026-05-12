# 🚀 Jobify — Ish Topish Platformasi

<div align="center">
  <img src="https://img.shields.io/badge/FastAPI-0.111-009688?style=for-the-badge&logo=fastapi" />
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python" />
  <img src="https://img.shields.io/badge/PostgreSQL-16-336791?style=for-the-badge&logo=postgresql" />
  <img src="https://img.shields.io/badge/Redis-7-DC382D?style=for-the-badge&logo=redis" />
  <img src="https://img.shields.io/badge/Docker-✓-2496ED?style=for-the-badge&logo=docker" />
  <img src="https://img.shields.io/badge/Celery-5.4-37814A?style=for-the-badge" />
</div>

---

## 📋 Loyiha haqida

**Jobify** — bu ish beruvchilar (HR/Company) va ish qidiruvchilar (Candidate) o'rtasida bog'lovchi platforma backend tizimi. Platforma orqali kompaniyalar vakansiyalar joylaydi, foydalanuvchilar resume yaratadi va vakansiyalarga apply qiladi.

---

## 🏗️ Texnologiyalar

| Texnologiya | Versiya | Maqsad |
|-------------|---------|--------|
| Python | 3.11 | Asosiy dasturlash tili |
| FastAPI | 0.111 | Web framework |
| PostgreSQL | 16 | Asosiy ma'lumotlar bazasi |
| SQLAlchemy | 2.0 | ORM |
| Alembic | 1.13 | Ma'lumotlar bazasi migratsiyalari |
| JWT (Jose) | 3.3 | Autentifikatsiya |
| Passlib/Bcrypt | 1.7 | Parol xashlash |
| Celery | 5.4 | Async tasklar (email) |
| Redis | 7 | Message broker / Cache |
| Docker | — | Konteynerizatsiya |

---

## 👥 Foydalanuvchi Rollari

| Rol | Huquqlar |
|-----|---------|
| **Admin** | Barcha foydalanuvchilarni boshqarish, statistika, vakansiyalarni o'chirish |
| **HR/Company** | Vakansiya yaratish/tahrirlash, kandidatlarni ko'rish, ariza statusini yangilash |
| **Candidate** | Resume CRUD, vakansiyaga apply, favorites, profil |

---

## 📁 Loyiha Strukturasi

```
jobify/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── auth.py       # Register, Login, Logout, Refresh, Change Password
│   │       │   ├── profile.py    # Candidate & Company profillari
│   │       │   ├── resume.py     # Resume CRUD + PDF upload
│   │       │   ├── vacancy.py    # Vacancy CRUD + Search/Filter
│   │       │   ├── apply.py      # Apply system + HR management
│   │       │   └── other.py      # Favorites, Notifications, Admin
│   │       └── router.py
│   ├── core/
│   │   ├── config.py             # Konfiguratsiya (pydantic-settings)
│   │   ├── security.py           # JWT, bcrypt
│   │   └── deps.py               # FastAPI dependencies (role checks)
│   ├── db/
│   │   └── session.py            # SQLAlchemy session
│   ├── models/
│   │   └── models.py             # Barcha DB modellari
│   ├── schemas/
│   │   └── schemas.py            # Pydantic schemas (validation)
│   ├── services/
│   │   ├── email_service.py      # SMTP email yuborish
│   │   └── notification_service.py
│   ├── tasks/
│   │   └── email_tasks.py        # Celery tasks
│   └── main.py                   # FastAPI app
├── alembic/                      # DB migratsiyalari
├── tests/
│   └── test_main.py
├── .env.example
├── alembic.ini
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## ⚡ Tez Ishga Tushirish

### 1. Docker orqali (tavsiya etiladi)

```bash
# Repozitoriyani klonlash
git clone https://github.com/username/jobify.git
cd jobify

# .env faylini sozlash
cp .env.example .env
# .env faylini tahrirlang

# Docker konteynerlarini ishga tushirish
docker-compose up -d

# API manzili
# http://localhost:8000
# Swagger: http://localhost:8000/docs
# Flower (Celery): http://localhost:5555
```

### 2. Local ishga tushirish

```bash
# Virtual environment yaratish
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Paketlarni o'rnatish
pip install -r requirements.txt

# .env faylini sozlang
cp .env.example .env

# PostgreSQL ma'lumotlar bazasini yaratish
createdb jobify_db

# Migratsiyalarni bajarish
alembic upgrade head

# Serverni ishga tushirish
uvicorn app.main:app --reload --port 8000
```

---

## 📡 API Endpointlar

### 🔐 Auth
| Method | Endpoint | Tavsif | Auth |
|--------|----------|--------|------|
| POST | `/api/v1/auth/register` | Ro'yxatdan o'tish | ❌ |
| POST | `/api/v1/auth/login` | Kirish | ❌ |
| POST | `/api/v1/auth/logout` | Chiqish | ❌ |
| POST | `/api/v1/auth/refresh` | Token yangilash | ❌ |
| POST | `/api/v1/auth/change-password` | Parol o'zgartirish | ✅ |
| GET | `/api/v1/auth/me` | Joriy foydalanuvchi | ✅ |

### 👤 Profile
| Method | Endpoint | Tavsif | Rol |
|--------|----------|--------|-----|
| GET | `/api/v1/profile/candidate` | Candidate profil | Candidate |
| PUT | `/api/v1/profile/candidate` | Profilni yangilash | Candidate |
| POST | `/api/v1/profile/candidate/avatar` | Avatar yuklash | Candidate |
| GET | `/api/v1/profile/company` | Kompaniya profil | HR |
| PUT | `/api/v1/profile/company` | Kompaniyani yangilash | HR |
| GET | `/api/v1/profile/company/{id}` | Ommaviy kompaniya | ❌ |

### 📄 Resume
| Method | Endpoint | Tavsif | Rol |
|--------|----------|--------|-----|
| GET | `/api/v1/resumes/` | Barcha resumelar | Candidate |
| POST | `/api/v1/resumes/` | Resume yaratish | Candidate |
| GET | `/api/v1/resumes/{id}` | Resume olish | Candidate |
| PUT | `/api/v1/resumes/{id}` | Resume yangilash | Candidate |
| DELETE | `/api/v1/resumes/{id}` | Resume o'chirish | Candidate |
| POST | `/api/v1/resumes/{id}/upload-pdf` | PDF yuklash | Candidate |

### 💼 Vacancy
| Method | Endpoint | Tavsif | Rol |
|--------|----------|--------|-----|
| GET | `/api/v1/vacancies/` | Vakansiyalar (search/filter/pagination) | ❌ |
| POST | `/api/v1/vacancies/` | Vakansiya yaratish | HR |
| GET | `/api/v1/vacancies/my` | O'z vakansiyalari | HR |
| GET | `/api/v1/vacancies/{id}` | Vakansiya detalları | ❌ |
| PUT | `/api/v1/vacancies/{id}` | Vakansiya yangilash | HR |
| DELETE | `/api/v1/vacancies/{id}` | Vakansiya o'chirish | HR |

### 📨 Apply
| Method | Endpoint | Tavsif | Rol |
|--------|----------|--------|-----|
| POST | `/api/v1/apply/{vacancy_id}` | Apply qilish | Candidate |
| GET | `/api/v1/apply/my` | O'z arizalari | Candidate |
| DELETE | `/api/v1/apply/{apply_id}` | Arizani bekor qilish | Candidate |
| GET | `/api/v1/apply/vacancy/{vacancy_id}` | Vakansiya arizalari | HR |
| PUT | `/api/v1/apply/{apply_id}/status` | Ariza statusini yangilash | HR |

### ⭐ Favorites
| Method | Endpoint | Tavsif |
|--------|----------|--------|
| GET | `/api/v1/favorites/` | Saqlangan vakansiyalar |
| POST | `/api/v1/favorites/{vacancy_id}` | Saqlash |
| DELETE | `/api/v1/favorites/{vacancy_id}` | O'chirish |

### 🔔 Notifications
| Method | Endpoint | Tavsif |
|--------|----------|--------|
| GET | `/api/v1/notifications/` | Bildirishnomalar |
| POST | `/api/v1/notifications/{id}/read` | O'qildi |
| POST | `/api/v1/notifications/read-all` | Barchasini o'qish |

### 👑 Admin
| Method | Endpoint | Tavsif |
|--------|----------|--------|
| GET | `/api/v1/admin/users` | Barcha foydalanuvchilar |
| PUT | `/api/v1/admin/users/{id}` | Foydalanuvchi yangilash |
| DELETE | `/api/v1/admin/users/{id}` | O'chirish |
| GET | `/api/v1/admin/stats` | Statistika |

---

## 🔍 Search & Filter (Vacancies)

```
GET /api/v1/vacancies/?search=python&location=toshkent&employment_type=remote&salary_min=5000000&page=1&size=20
```

| Parametr | Turi | Tavsif |
|----------|------|--------|
| `search` | string | Sarlavha, tavsif, skilllar bo'yicha qidiruv |
| `location` | string | Shahar bo'yicha filter |
| `employment_type` | enum | full_time, part_time, remote, contract, internship |
| `experience_level` | enum | junior, middle, senior, lead, no_experience |
| `salary_min` | int | Minimal maosh |
| `salary_max` | int | Maksimal maosh |
| `company_id` | int | Kompaniya bo'yicha filter |
| `page` | int | Sahifa raqami |
| `size` | int | Sahifa hajmi (max 100) |

---

## 🛡️ Validatsiyalar

- ✅ Candidate bir vakansiyaga **faqat 1 marta** apply qila oladi
- ✅ **Deadline o'tgan** vakansiyaga apply qilib bo'lmaydi
- ✅ Faqat **PDF** format resume yuklanadi
- ✅ Maksimal fayl hajmi: **5MB**
- ✅ Parolda kamida **bitta raqam** bo'lishi kerak
- ✅ salary_max >= salary_min bo'lishi shart

---

## 🔒 Security

- **JWT Bearer** token authentication
- **Bcrypt** parol hashing
- **Role-based** access control (Admin > HR > Candidate)
- Refresh token **revoke** mexanizmi
- CORS middleware

---

## 🧪 Testlar

```bash
# Pytest o'rnatish
pip install pytest pytest-asyncio httpx

# Testlarni ishga tushirish
pytest tests/ -v

# Coverage bilan
pytest tests/ --cov=app --cov-report=html
```

---

## 🌱 Ma'lumotlar Bazasi Modellari

```
User ──────────── CandidateProfile
     ──────────── CompanyProfile ──── Vacancy ──── Apply ──── User (candidate)
     ──────────── Resume ────────────────────────── Apply
     ──────────── Favorite ──────────── Vacancy
     ──────────── Notification
     ──────────── RefreshToken
```

---

## 📧 Email Bildirishnomalar (Celery)

Celery va Redis orqali asinxron email yuborish:
- Ro'yxatdan o'tganda xush kelibsiz emaili
- Ariza holati o'zgarganda bildirishnoma

```bash
# Celery worker ishga tushirish
celery -A app.tasks.email_tasks.celery_app worker --loglevel=info

# Flower monitoring
celery -A app.tasks.email_tasks.celery_app flower
```

---

## 📦 Muhit O'zgaruvchilar

`.env.example` faylini `.env` ga ko'chirib, quyidagi qiymatlarni to'ldiring:

| O'zgaruvchi | Tavsif |
|-------------|--------|
| `DATABASE_URL` | PostgreSQL ulanish URL |
| `SECRET_KEY` | JWT secret key (tasodifiy uzun satr) |
| `REDIS_URL` | Redis ulanish URL |
| `SMTP_*` | Email sozlamalari |

---

## 🗄️ DrawSQL Database Design

Database diagrammasi: [DrawSQL link qo'shing]

---

## 📮 Postman Collection

`postman_collection.json` faylini Postman'ga import qiling:
1. Postman → Import → `postman_collection.json`
2. `base_url` environment o'zgaruvchisini `http://localhost:8000` ga o'rnating
3. Login qilib, tokenni `Bearer Token` ga qo'ying

---

## 👨‍💻 Muallif

**[Ismingiz]**  
GitHub: [@username](https://github.com/username)  
Email: email@example.com

---

<div align="center">
Made with ❤️ in Uzbekistan
</div>

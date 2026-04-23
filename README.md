# 🥗 NutriInst

Plataforma web completa para instituciones de nutrición. Conecta estudiantes con nutriólogos ofreciendo gestión de citas, mensajería, planes nutricionales, videoconsultas en tiempo real y más.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=flat&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat&logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

---

## ✨ Funcionalidades

| Módulo | Descripción |
|---|---|
| 🔐 **Autenticación** | Registro e inicio de sesión separado para estudiantes y nutriólogos |
| 📅 **Citas** | Agendado, cancelación y seguimiento de citas presenciales |
| 💬 **Mensajería** | Chat en tiempo real entre estudiante y nutriólogo con opción de bloqueo |
| 📋 **Planes nutricionales** | El nutriólogo crea y comparte planes personalizados por alumno |
| 🎥 **Videoconsultas** | Consultas a distancia vía Jitsi Meet (sin costo, sin instalación) |
| 🗺️ **Farmacias cercanas** | Mapa con farmacias próximas usando Google Maps Places API |
| 📺 **Videobiblioteca** | Búsqueda de videos de nutrición en YouTube con reproductor integrado |

---

## 🖼️ Roles

- **Paciente (Estudiante)** — Panel verde. Agenda citas, chatea, ve su plan, solicita videoconsultas, explora la videobiblioteca y busca farmacias.
- **Nutriólogo** — Panel azul. Gestiona citas, responde mensajes, crea planes nutricionales, confirma/rechaza videoconsultas y termina consultas.

---

## 🚀 Instalación local

### 1. Clona el repositorio

```bash
git clone https://github.com/He4rtZzzz/nutriapp-flask.git
cd nutriapp-flask
```

### 2. Crea y activa el entorno virtual

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux / macOS
python -m venv .venv
source .venv/bin/activate
```

### 3. Instala las dependencias

```bash
pip install -r requirements.txt
```

### 4. Configura las variables de entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
SECRET_KEY=tu-clave-secreta-aqui
DATABASE_URL=sqlite:///nutriinst.db
GOOGLE_MAPS_API_KEY=tu-api-key-de-google-maps
YOUTUBE_API_KEY=tu-api-key-de-youtube
```

> **¿Cómo obtener las API Keys?**
> - Google Maps: [console.cloud.google.com](https://console.cloud.google.com) → habilitar *Places API (New)*
> - YouTube: [console.cloud.google.com](https://console.cloud.google.com) → habilitar *YouTube Data API v3*

### 5. Ejecuta la aplicación

```bash
python run.py
```

Abre tu navegador en **http://127.0.0.1:5000**

---

## 🗂️ Estructura del proyecto

```
nutriapp-flask/
│
├── app/
│   ├── __init__.py            # Factory function create_app()
│   ├── extensions.py          # SQLAlchemy, instancias compartidas
│   ├── models.py              # Modelos: User, Appointment, Message,
│   │                          #          BlockedChat, NutritionPlan, VideoConsultation
│   ├── blueprints/
│   │   └── auth.py            # Todas las rutas de la aplicación
│   └── templates/             # Plantillas HTML (Jinja2)
│       ├── base.html
│       ├── student_dashboard.html
│       ├── nutri_dashboard.html
│       ├── videollamada.html
│       └── ...
│
├── config.py                  # Configuración (carga .env)
├── run.py                     # Punto de entrada
├── requirements.txt
└── .gitignore
```

---

## 🔧 Stack tecnológico

- **Backend**: Flask 3.x, SQLAlchemy, Flask-WTF (CSRF)
- **Base de datos**: SQLite (desarrollo) — compatible con PostgreSQL en producción
- **Videollamadas**: [Jitsi Meet](https://meet.jit.si) (gratuito, sin API key)
- **Mapas**: Google Maps JavaScript API + Places API (New)
- **Videos**: YouTube Data API v3
- **Frontend**: HTML5, CSS3 vanilla, Font Awesome 6

---

## 📌 Variables de entorno requeridas

| Variable | Descripción |
|---|---|
| `SECRET_KEY` | Clave secreta de Flask para sesiones y CSRF |
| `DATABASE_URL` | URL de la base de datos (default: SQLite) |
| `GOOGLE_MAPS_API_KEY` | API Key de Google Maps (Places API) |
| `YOUTUBE_API_KEY` | API Key de YouTube Data API v3 |

---

## 📄 Licencia

MIT © 2026 [He4rtZzzz](https://github.com/He4rtZzzz)

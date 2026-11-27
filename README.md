# Conciliador Bancario

Aplicación web para automatizar la conciliación bancaria: compara el extracto del banco contra el auxiliar contable, cruza movimientos por valor, clasifica las partidas conciliatorias en 4 reglas y genera el informe en Excel.

## Stack

- **Backend:** Django 5.2+/6.x, Django REST Framework, drf-spectacular (Swagger/OpenAPI), pandas, openpyxl.
- **Base de datos:** PostgreSQL en producción (Render), SQLite en desarrollo.
- **Frontend:** React 19 + Vite + TailwindCSS + Recharts.
- **Despliegue:** Render (Blueprint `render.yaml`) con PostgreSQL administrado.

> Los archivos Excel (extracto, auxiliar y resultado) se guardan como binarios en la base de datos para que sobrevivan a reinicios del servicio en Render (el disco de los Web Services es efímero).

## Estructura

```
backend/
├── manage.py
├── build.sh                  # build para Render
├── conciliador/              # configuración Django
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── core/
    ├── models.py             # Banco, CuentaBancaria, Conciliacion, PartidaPendiente
    ├── serializers.py
    ├── views.py              # vistas DRF documentadas
    ├── urls.py
    ├── admin.py
    ├── parsers/              # lectores por banco + contabilidad
    ├── engine/               # cruce, clasificación y fórmula
    ├── exportador/           # Excel institucional
    ├── management/commands/  # seed_bancos
    └── tests/                # tests reales (parsers, cruce, API)

frontend/
└── src/
    ├── pages/                # Dashboard, NuevaConciliación, Historial, Cuentas
    ├── components/
    ├── services/api.ts
    └── types/
```

## Desarrollo local

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_bancos
python manage.py runserver
```

- API: `http://localhost:8000/api/`
- **Swagger:** `http://localhost:8000/api/docs/`
- **Redoc:** `http://localhost:8000/api/redoc/`
- **Schema OpenAPI:** `http://localhost:8000/api/schema/`
- Admin: `http://localhost:8000/admin/` (crea un usuario con `createsuperuser`)

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Vite corre en `http://localhost:5173` y hace proxy de `/api` hacia `http://localhost:8000`.
Para apuntar a otro backend usa `VITE_PROXY_TARGET`.

## Endpoints principales

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/bancos` | Bancos soportados |
| GET | `/api/cuentas` | Cuentas registradas |
| POST | `/api/cuentas` | Registrar cuenta |
| POST | `/api/conciliar` | Procesar los dos Excel y descargar el resultado |
| GET | `/api/conciliaciones` | Historial |
| GET | `/api/conciliaciones/{id}/detalle` | Diagnóstico del descuadre |
| GET | `/api/conciliaciones/{id}/descargar` | Descargar Excel histórico |
| GET | `/api/estadisticas` | KPIs y datos para el dashboard |
| GET | `/api/docs/` | Swagger UI |

El `{id}` acepta tanto `1` como `conc-001`.

## Reglas de conciliación

1. Crédito en banco sin débito en contabilidad → **consignaciones y ND pendientes por registrar en libros** (+).
2. Débito en banco sin crédito en contabilidad → **giros y NC pendientes por registrar en libros** (−).
3. Crédito en contabilidad sin débito en banco → **cheques pendientes de cobro en extracto** (+).
4. Débito en contabilidad sin crédito en banco → **notas débito no registradas en extracto** (−).

```
Saldo según libros = Saldo extracto + R1 − R2 + R3 − R4
```

## Tests

```bash
cd backend
python manage.py test -v 2
```

## Docker

```bash
docker compose up --build
```

Levanta PostgreSQL, el backend Django (puerto 8000) y el frontend Vite (puerto 5173).

## Despliegue en Render

1. Sube el proyecto a un repositorio de GitHub/GitLab.
2. En Render: **New → Blueprint** y selecciona el repositorio. Render leerá `render.yaml`.
3. El blueprint crea:
   - `conciliador-db`: PostgreSQL.
   - `conciliador-backend`: Web Service Python (`backend/build.sh` + gunicorn).
   - `conciliador-frontend`: Static Site (build de Vite).
4. Espera los builds. Las URLs asignadas son:
   - Backend: `https://conciliador-backend-bptx.onrender.com`
   - Frontend: `https://conciliador-frontend-m7zu.onrender.com`
5. Swagger queda publicado en `https://conciliador-backend-bptx.onrender.com/api/docs/`.

### Variables de entorno del backend

| Variable | Valor |
|---|---|
| `SECRET_KEY` | generada por Render |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | `.onrender.com` |
| `CSRF_TRUSTED_ORIGINS` | `https://*.onrender.com` |
| `CORS_ALLOW_ALL_ORIGINS` | `True` (ajústalo a tu dominio si lo deseas) |
| `DATABASE_URL` | tomada de `conciliador-db` |
| `PYTHON_VERSION` | `3.12.11` |

### Variables del frontend

| Variable | Valor |
|---|---|
| `VITE_API_URL` | `https://conciliador-backend-bptx.onrender.com` |

`frontend/src/services/api.ts` acepta tanto la URL completa como solo el host (antepone `https://`).

### Notas de producción

- El plan gratuito de Render puede tardar en “despertar” el servicio; la primera petición puede demorar.
- La base PostgreSQL gratuita de Render tiene vigencia limitada; revisa el plan antes de la entrega final.
- Si quieres restringir CORS, cambia `CORS_ALLOW_ALL_ORIGINS=False` y define `CORS_ALLOWED_ORIGINS=https://conciliador-frontend-m7zu.onrender.com`.
- Si Render asigna un subdominio distinto al esperado (porque `conciliador-backend` ya está tomado), actualiza `VITE_API_URL` con la URL real del backend y vuelve a desplegar el frontend (los static sites guardan esa variable en tiempo de build).

## Autor

Carolina Romero

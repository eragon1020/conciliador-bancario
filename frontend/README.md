# Frontend - Conciliador Bancario

Interfaz React 19 + Vite + TailwindCSS + Recharts para el Conciliador Bancario.

## Desarrollo

```bash
npm install
npm run dev
```

El servidor corre en `http://localhost:5173` y hace proxy de `/api` hacia
`http://localhost:8000` (configurable con `VITE_PROXY_TARGET`).

## Build

```bash
npm run build
```

Genera la carpeta `dist/`. En Render se publica como Static Site.

## Variables de entorno

| Variable | Descripción |
|---|---|
| `VITE_API_URL` | URL pública del backend. Si se omite, usa `/api` (proxy local). |
| `VITE_PROXY_TARGET` | Destino del proxy de Vite en desarrollo. |

## Estructura

- `src/pages/` → Dashboard, Nueva Conciliación, Historial, Cuentas.
- `src/components/` → Dropzone, KPI, modal de auditoría, layout.
- `src/services/api.ts` → cliente Axios de la API Django.
- `src/types/` → tipos compartidos.

La documentación completa del proyecto está en el `README.md` de la raíz.

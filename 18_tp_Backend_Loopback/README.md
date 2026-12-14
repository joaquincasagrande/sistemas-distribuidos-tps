# TP 18 — BackEnd API REST con LoopBack 4 y MongoDB

Implementación de una API REST en capas siguiendo una arquitectura **BFF (Backend For Frontend)** con **LoopBack 4** (Node.js + TypeScript) y persistencia en **MongoDB Atlas**, de acuerdo con la consigna en [API_REST_Loopback-2.pdf](API_REST_Loopback-2.pdf).

## Arquitectura y Capas

```text
OpenAPI Explorer (/explorer) / Cliente HTTP
        │
        ▼
Controllers (REST / OpenAPI) ──► ArticuloController, UsuarioController, CarritoController
        │
        ▼
Repositories (CRUD)          ──► ArticuloRepository, UsuarioRepository, CarritoRepository
        │
        ▼
DataSource (MongoDB)         ──► MongodbDataSource (loopback-connector-mongodb + dotenv)
        │
        ▼
MongoDB Atlas                ──► Base de datos loopback_tp18
```

## Cobertura de Ejercicios

- **Ejercicio 1:** Proyecto base `api-rest-loopback` conectado a MongoDB Atlas mediante `MongodbDataSource`, con modelos `Articulo` y `Carrito`, sus repositorios y controladores CRUD.
- **Ejercicio 2:** Validación de operaciones CRUD (`POST`, `GET`, `PATCH`, `PUT`, `DELETE`) desde la interfaz **OpenAPI Explorer** (`/explorer`).
- **Ejercicio 3:** Verificación de persistencia de documentos en **MongoDB Compass** sobre la base `loopback_tp18`.
- **Ejercicio 4:** Incorporación del modelo `Usuario` junto con `UsuarioRepository` y `UsuarioController`, probado desde OpenAPI Explorer y verificado en Compass.

## Modelos Implementados

| Modelo | Colección | Propiedades principales |
| :--- | :--- | :--- |
| **`Articulo`** | `Articulo` | `id` (auto), `codigo`, `descripcion`, `costo` |
| **`Usuario`** | `Usuario` | `id` (auto), `nombre`, `email` |
| **`Carrito`** | `Carrito` | `id` (auto), `usuarioId`, `articulosIds` (`string[]`), `fechaCreacion`, `estado` |

## Estructura

```text
18_tp_Backend_Loopback/
├── API_REST_Loopback-2.pdf
├── .gitignore
├── README.md
└── api-rest-loopback/
    ├── .env.example
    ├── .gitignore
    ├── package.json
    ├── tsconfig.json
    └── src/
        ├── application.ts
        ├── env.ts
        ├── index.ts
        ├── sequence.ts
        ├── controllers/
        │   ├── articulo.controller.ts
        │   ├── carrito.controller.ts
        │   ├── ping.controller.ts
        │   └── usuario.controller.ts
        ├── datasources/
        │   └── mongodb.datasource.ts
        ├── models/
        │   ├── articulo.model.ts
        │   ├── carrito.model.ts
        │   └── usuario.model.ts
        └── repositories/
            ├── articulo.repository.ts
            ├── carrito.repository.ts
            └── usuario.repository.ts
```

## Cómo ejecutarlo

### 1. Variables de entorno
Crear un archivo `.env` (en `18_tp_Backend_Loopback/.env` o `18_tp_Backend_Loopback/api-rest-loopback/.env`) a partir de [api-rest-loopback/.env.example](api-rest-loopback/.env.example):

```env
MONGODB_URL=mongodb+srv://<usuario>:<password>@<cluster>.mongodb.net/loopback_tp18?retryWrites=true&w=majority
```

> Si la URL no incluye nombre de base de datos en la ruta, `MongodbDataSource` utiliza `loopback_tp18` por defecto (puede sobrescribirse con `MONGODB_DATABASE`).

### 2. Instalación y arranque
Desde `18_tp_Backend_Loopback/api-rest-loopback/`:

```powershell
npm install --legacy-peer-deps --no-audit --no-fund
npm start
```

> Se utiliza `--legacy-peer-deps` por la diferencia de `peerDependencies` entre `@loopback/boot@^9.0.1` y `@loopback/core@^8.0.1` generada por `@loopback/cli@8.0.1`.

### 3. Endpoints disponibles

Con el servidor corriendo en `http://127.0.0.1:3000`:

- **Health check:** `GET /ping`
- **OpenAPI Spec:** `GET /openapi.json`
- **OpenAPI Explorer (Swagger UI):** `http://127.0.0.1:3000/explorer`

| Recurso | Rutas CRUD expuestas |
| :--- | :--- |
| **Artículos** | `POST /articulos`, `GET /articulos`, `GET /articulos/count`, `GET /articulos/{id}`, `PATCH /articulos`, `PATCH /articulos/{id}`, `PUT /articulos/{id}`, `DELETE /articulos/{id}` |
| **Usuarios** | `POST /usuarios`, `GET /usuarios`, `GET /usuarios/count`, `GET /usuarios/{id}`, `PATCH /usuarios`, `PATCH /usuarios/{id}`, `PUT /usuarios/{id}`, `DELETE /usuarios/{id}` |
| **Carritos** | `POST /carritos`, `GET /carritos`, `GET /carritos/count`, `GET /carritos/{id}`, `PATCH /carritos`, `PATCH /carritos/{id}`, `PUT /carritos/{id}`, `DELETE /carritos/{id}` |

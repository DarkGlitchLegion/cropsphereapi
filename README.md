# CropSphere API

CropSphere is a FastAPI service for farm, field, crop, and user-role management. It uses PostgreSQL, SQLAlchemy, Alembic, and PostGIS. Farm and field boundaries are GeoJSON at the API boundary and SRID 4326 geometries in the database.

## Requirements

- Python 3.10 or newer
- PostgreSQL
- PostGIS installed for the PostgreSQL server

## Local Setup

Create and activate a virtual environment, then install the project dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set the connection URLs and token secret. Generate a secret with:

```bash
openssl rand -hex 32
```

Use the generated value for `JWT_SECRET_KEY`. Keep `.env` private and never commit real passwords or secrets.

## PostgreSQL and PostGIS

Install PostGIS on the machine or container running PostgreSQL. Connect to the `cropsphere` database as a database administrator and enable the extension:

```sql
CREATE EXTENSION IF NOT EXISTS postgis;
```

Use separate PostgreSQL roles for the API and migrations. Set `DATABASE_URL` to the least-privilege API role, and `MIGRATION_DATABASE_URL` to a schema-owner role used only to run Alembic. The migration role needs permission to create objects in the target schema. The API role needs schema usage plus select/insert/update/delete on the application tables and usage on the enum types.

Run the migration from the project root:

```bash
alembic upgrade head
```

The initial migration creates the seven tables represented by the current models: `users`, `roles`, `user_roles`, `farms`, `fields`, `crop_types`, and `field_crops`. It enables PostGIS, adds foreign keys and spatial indexes, and seeds the `admin`, `researcher`, `farmer`, and `analyst` roles. It does not create `activity_logs`; that table has no model yet.

## Start the API

```bash
uvicorn main:app --reload
```

Interactive API documentation is available at <http://127.0.0.1:8000/docs>. The database health check is `GET /health/database`.

## System Flow

```mermaid
flowchart TD
    A[Client] --> B[FastAPI API]
    B --> C{Registration or login?}
    C -->|Registration| D[Validate request and strong password]
    D --> E[Hash password with Argon2id]
    E --> F[(PostgreSQL)]
    F --> G[Create user and assign farmer role]

    C -->|Login| H[Validate email and password]
    H --> I{Credentials valid and account active?}
    I -->|No| J[Return 401 unauthorized]
    I -->|Yes| K[Create signed JWT]
    K --> L[Return bearer access token]

    L --> M[Protected API request]
    M --> N[Verify JWT and active user]
    N --> O{Authorized for resource?}
    O -->|No| P[Return 403 forbidden]
    O -->|Yes| Q[Execute SQLAlchemy service]
    Q --> F

    F --> R{Farm or field boundary?}
    R -->|Yes| S[Use PostGIS geometry with SRID 4326]
    R -->|No| T[Return JSON response]
    S --> T
```

## Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ FARMS : owns
    USERS ||--o{ USER_ROLES : has
    ROLES ||--o{ USER_ROLES : assigns
    FARMS ||--o{ FIELDS : contains
    FIELDS ||--o{ FIELD_CROPS : has
    CROP_TYPES ||--o{ FIELD_CROPS : defines

    USERS {
        uuid id PK
        varchar first_name
        varchar middle_name
        varchar last_name
        varchar email UK
        text password_hash
        enum is_active
        timestamptz created_at
        timestamptz updated_at
    }

    ROLES {
        uuid id PK
        varchar name UK
        text description
        timestamptz created_at
        timestamptz updated_at
    }

    USER_ROLES {
        uuid id PK
        uuid user_id FK
        uuid role_id FK
        timestamptz created_at
        timestamptz updated_at
    }

    FARMS {
        uuid id PK
        uuid owner_id FK
        varchar farm_name UK
        text description
        varchar address
        varchar municipality
        varchar province
        numeric total_area_ha
        geometry boundary
        timestamptz created_at
        timestamptz updated_at
    }

    FIELDS {
        uuid id PK
        uuid farm_id FK
        varchar field_name UK
        numeric area_ha
        geometry boundary
        numeric elevation_m
        numeric slope_degree
        timestamptz created_at
        timestamptz updated_at
    }

    CROP_TYPES {
        uuid id PK
        varchar crop_code UK
        varchar common_name
        varchar scientific_name
        varchar crop_family
        text description
        enum is_active
        timestamptz created_at
        timestamptz updated_at
    }

    FIELD_CROPS {
        uuid id PK
        uuid field_id FK
        uuid crop_type_id FK
        timestamptz planting_date
        timestamptz expected_harvest_date
        timestamptz actual_harvest_date
        integer estimated_harvest_count
        varchar planting_method
        enum status
        timestamptz created_at
        timestamptz updated_at
    }
```

## Authentication

Registration and login are public. New registrations receive the `farmer` role; they cannot set their own roles or farm owner ID. Other API routes require a bearer token. Access tokens expire after 30 minutes. Registration is limited to 5 requests per minute and login to 10 requests per minute.

Register a user:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"first_name":"Ada","last_name":"Farmer","email":"ada@example.com","password":"replace-with-a-strong-password"}'
```

Log in and copy the returned `access_token`:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"ada@example.com","password":"replace-with-a-strong-password"}'
```

Use it to access the current-user endpoint or protected resource routes:

```bash
curl http://127.0.0.1:8000/api/v1/auth/me \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

To bootstrap the first administrator, register that account first, then run:

```bash
python -m services.bootstrap_admin ada@example.com
```

The bootstrap command refuses to run once an admin role has already been assigned. Afterward, user, role, and user-role administration is admin-only. Farm owners can access their own farm data; admins can access all farms. Crop types are readable by authenticated users and writable by admins.

## API Routes

All resource routes are under `/api/v1` and require `Authorization: Bearer <token>` unless stated otherwise.

| Resource | Collection | Item operations |
| --- | --- | --- |
| Authentication | `POST /auth/register` (public), `POST /auth/login` (public) | `GET /auth/me` |
| Users (admin) | `GET, POST /users/` | `GET, PATCH, DELETE /users/{user_id}` |
| Roles (admin) | `GET, POST /roles/` | `GET, PATCH, DELETE /roles/{role_id}` |
| User roles (admin) | `GET, POST /user-roles/` | `GET, PATCH, DELETE /user-roles/{user_role_id}` |
| Farms | `GET, POST /farms/` | `GET, PATCH, DELETE /farms/{farm_id}` |
| Fields | `GET, POST /fields/` | `GET, PATCH, DELETE /fields/{field_id}` |
| Crop types | `GET, POST /crop-types/` | `GET, PATCH, DELETE /crop-types/{crop_type_id}` |
| Field crops | `GET, POST /field-crops/` | `GET, PATCH, DELETE /field-crops/{field_crop_id}` |

Collection routes accept `offset` and `limit` query parameters. The limit is capped at 100.

Farm creation assigns the authenticated user as owner; do not include `owner_id` in the request body. Farm boundaries use GeoJSON `MultiPolygon`; field boundaries use GeoJSON `Polygon`. Coordinates are longitude/latitude in EPSG:4326, and polygon rings must be closed and valid. For example:

```json
{
  "farm_name": "North Farm",
  "boundary": {
    "type": "MultiPolygon",
    "coordinates": [[[[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]]]
  }
}
```

Field-crop records include an optional nonnegative `estimated_harvest_count` integer for harvest-count predictions, including estimates produced from Gaussian splats. Update it through the field-crop create or patch endpoints when a new estimate is available.

## Rate Limiting

Rate limits use in-memory, per-process counters. This is suitable for local development or a single API process. With multiple workers or instances, each process tracks limits independently; enforce shared limits at an API gateway or reverse proxy if you scale out.

## Project Layout

- `api/`: versioned FastAPI routes and authentication dependencies
- `database/`: SQLAlchemy base and engine/session configuration
- `migrations/`: Alembic environment and schema revisions
- `models/`: SQLAlchemy table definitions
- `schemas/`: Pydantic request/response schemas
- `services/`: CRUD, authentication, and first-admin bootstrap logic
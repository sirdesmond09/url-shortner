# URL Shortener Service

This is a production-ready URL shortening service built with Django REST Framework, PostgreSQL, and ready to go on Docker. Features include custom aliases, expiration (TTL), click tracking with geographic data, and JWT authentication.

## Features

- **URL Shortening**: Generate unique short codes (6-8 characters) or use custom aliases
- **Custom Aliases**: Support for user-defined aliases (e.g., `mysite.com/launch-2024`)
- **Expiration (TTL)**: Optional expiration for short URLs
- **Click Tracking**: Track clicks with metadata including:
  - Timestamp
  - Referrer
  - User Agent (browser/OS detection)
  - IP-based geographic information (country level)
- **User Management**: JWT authentication with user-specific URL management
- **API Documentation**: Swagger/OpenAPI documentation via DRF Spectacular

## Tech Stack

- **Framework**: Django + Django REST Framework
- **Database**: PostgreSQL
- **Containerization**: Docker + Docker Compose
- **Cache**: Redis (with a fall back to local memory)
- **API Docs**: drf-spectacular (Swagger/OpenAPI)

## Prerequisites

- Docker and Docker Compose installed
- Git

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/sirdesmond09/url-shortner.git
cd url_shortner
```

### 2. Environment Setup

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and set your configuration values

### 2.1. Settings Module Configuration

The project supports multiple settings modules for different environments. Set `DJANGO_SETTINGS_MODULE` in your `.env` file:

- **`settings.local`** - Local development (DEBUG=True, relaxed security)
- **`settings.staging`** - Staging environment
- **`settings.prod`** - Production environment
- **`settings.test`** - Test environment (used automatically by pytest)

Example `.env` entry:
```env
DJANGO_SETTINGS_MODULE=settings.local
```

### 3. Run the Application

**Option A: Using the provided script (recommended)**

```bash
chmod +x run.sh
./run.sh
```

This script will:
1. Build Docker images
2. Start database and Redis services
3. Run migrations
4. Run tests
5. Start all services if tests pass

**Option B: Manual Docker Compose**

```bash
# Build and start all services
docker-compose up --build

# Or run in detached mode
docker-compose up -d
```

### 4. Access the Application

- **API**: http://localhost:8000/api/v1/
- **Admin Panel**: http://localhost:8000/admin/
- **API Documentation (Swagger)**: http://localhost:8000/schema/swagger-ui/
- **API Documentation (ReDoc)**: http://localhost:8000/schema/redoc/

### 5. Create a Superuser

To access the admin panel, create a superuser:

```bash
docker-compose exec app python manage.py createsuperuser
```

## Architecture Overview

At a high level, the system is optimized around **fast reads for redirects** and clean separation of concerns.

![Architecture Diagram](diagram.png)

Code structure (why it's split this way):
- **`core`**: owns the data layer (models like `User`, `ShortURL`, `ClickEvent`) so other apps depend on one place for domain objects.
- **`accounts`**: authentication + user endpoints only (single user type, JWT), no throttles/permissions noise.
- **`shortener`**: URL CRUD + redirect flow + analytics recording (keeps high-read redirect logic isolated).
- **`utils`**: shared building blocks (pagination, exceptions/renderer, short-code generation, IP/UA/country helpers).

## API Endpoints

### Authentication

- `POST /api/v1/accounts/signup/` - User registration
- `POST /api/v1/accounts/auth/login/` - User login
- `GET /api/v1/accounts/auth/logout/` - User logout
- `GET /api/v1/accounts/auth/me/` - Get current user profile

### URL Management

- `POST /api/v1/urls/` - Create a short URL
- `GET /api/v1/urls/` - List user's URLs (paginated)
- `GET /api/v1/urls/{short_code}/` - Get URL details
- `DELETE /api/v1/urls/{short_code}/` - Delete/deactivate a URL

### Redirect

- `GET /{short_code}/` - Redirect to original URL (public endpoint)


## Running Tests

```bash
chmod +x test.sh
./run.sh
```

## Key Design Decisions

1. **UUID Primary Keys**: All models use UUIDs (`uid`) instead of auto-incrementing integers for better security and distributed system compatibility.

2. **Collision Handling**: Short code generation uses database-level uniqueness constraints with retry logic, avoiding race conditions without pre-check queries.

3. **Caching Strategy**: Short URLs are cached for 5 minutes to optimize redirect performance. Redis is used if available, otherwise falls back to local memory cache.

4. **Geographic Lookup**: Uses `ip-api.com` (HTTP) for country-level IP geolocation with 24-hour caching to minimize external API calls.

5. **User-Agent Parsing**: Lightweight browser/OS detection without external libraries for fast redirect handling.

6. **Soft Deletion**: URLs are deactivated (not deleted) to preserve click history and analytics.

## Security Considerations

- JWT authentication for API access
- Password validation with custom validators (uppercase, lowercase, digit, special character)
- XSS prevention middleware on all views
- URL validation (HTTP/HTTPS only)
- Reserved alias protection (prevents conflicts with system routes)

## Performance Optimizations

- Database indexes on frequently queried fields (`short_code`, `user + created_at`)
- Query optimization with `select_related` in admin and views
- Caching of short URL lookups
- Efficient click tracking with atomic transactions

## What we can improve with more time

1. **Rate Limiting**: Add rate limiting to prevent abuse
2. **Bulk Operations**: Support bulk URL creation/deletion
3. **QR Code Generation**: Auto-generate QR codes for short URLs
4. **Custom Domains**: Allow users to use their own domains

## Time Spent

Approximately around **6 hours** was spent on this project, including:
- Initial codebase setup
- Implementation of accounts, URL shortening and redirection logic
- Click tracking with geographic data
- JWT authentication and user management
- Testing and documentation
- Docker setup and configuration
- Documentation
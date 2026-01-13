# Calendar Application with Domain-Driven Design

A production-ready calendar management system built with FastAPI, implementing strict Domain-Driven Design (DDD) and Clean Architecture principles.

## 📋 Table of Contents

- [Overview](#overview)
- [Business Problem](#business-problem)
- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Setup Instructions](#setup-instructions)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Example API Requests](#example-api-requests)
- [Testing](#testing)
- [Future Improvements](#future-improvements)

---

## 🎯 Overview

This Calendar Application is a comprehensive task and leave management system that demonstrates enterprise-grade software architecture. It showcases:

- **Domain-Driven Design (DDD)** - Business logic in pure domain entities
- **Clean Architecture** - Clear separation of concerns across layers
- **Async/Await** - Modern asynchronous Python with FastAPI
- **Type Safety** - Full type hints with Pydantic v2
- **JWT Authentication** - Secure token-based authentication
- **RESTful API** - Well-designed HTTP API with OpenAPI documentation

---

## 💼 Business Problem

Organizations need to manage multiple aspects of their calendar:

1. **Todo Management** - Track tasks with priorities, due dates, and statuses
2. **Leave Management** - Handle employee leave requests with approval workflows
3. **Holiday Tracking** - Maintain public holidays that affect the entire organization
4. **Calendar Views** - Aggregate all calendar items into unified daily, weekly, and monthly views

### Challenges Addressed:

- **Overlapping Leaves** - Prevent users from requesting overlapping leave periods
- **Approval Workflow** - Enforce proper authorization for leave approval/rejection
- **Status Transitions** - Ensure todos and leaves follow valid state transitions
- **Data Integrity** - Maintain consistency across related entities
- **Scalability** - Structure code for growth and changing requirements

---

## ✨ Key Features

### Todo Management
- ✅ Create, update, and delete todos
- ✅ Set priorities (LOW, MEDIUM, HIGH, URGENT)
- ✅ Track status (PENDING, IN_PROGRESS, COMPLETED, CANCELLED)
- ✅ Set due dates
- ✅ Complete and cancel todos with validation
- ✅ Filter todos by status
- ✅ Overdue detection

### Leave Management
- ✅ Request leaves with date ranges
- ✅ Multiple leave types (CASUAL, SICK, UNPAID, ANNUAL)
- ✅ Approval/rejection workflow (admin only)
- ✅ Prevent overlapping leave requests
- ✅ Cancel leave requests
- ✅ Track approval history
- ✅ Rejection reasons

### Holiday Management
- ✅ Create public holidays (admin only)
- ✅ Set recurring holidays
- ✅ Query by year or month
- ✅ Update and delete holidays

### Calendar Views
- ✅ **Daily View** - All items for a specific date
- ✅ **Weekly View** - 7-day calendar view
- ✅ **Monthly View** - Full month with all items
- ✅ Aggregate todos, leaves, and holidays

### Authentication & Authorization
- ✅ User registration
- ✅ JWT-based authentication
- ✅ Role-based access (admin vs regular user)
- ✅ Secure password hashing (bcrypt)

---

## 🛠 Tech Stack

### Core Framework
- **Python 3.11+** - Modern async Python
- **FastAPI** - High-performance async web framework
- **Pydantic v2** - Data validation and settings management
- **Uvicorn** - ASGI server

### Database
- **SQLAlchemy 2.x** - Async ORM
- **PostgreSQL** - Primary database (production)
- **SQLite** - Development/testing database
- **Alembic** - Database migrations
- **asyncpg** - Async PostgreSQL driver
- **aiosqlite** - Async SQLite driver

### Security
- **python-jose** - JWT token handling
- **passlib[bcrypt]** - Password hashing

### Development
- **pytest** - Testing framework
- **pytest-asyncio** - Async test support
- **httpx** - Async HTTP client for testing
- **black** - Code formatting
- **ruff** - Fast Python linter
- **mypy** - Static type checking

---

## 🏗 Architecture

This application follows **Clean Architecture** with **Domain-Driven Design**:

```
┌──────────────────────────────────────────┐
│     Presentation Layer (FastAPI)         │
│  • Routers (HTTP handlers)               │
│  • Schemas (Pydantic models)             │
│  • Dependencies (DI)                     │
└──────────────────────────────────────────┘
                  ↓
┌──────────────────────────────────────────┐
│     Application Layer (Use Cases)        │
│  • CreateTodoUseCase                     │
│  • ApproveLeaveUseCase                   │
│  • GetCalendarViewUseCase                │
└──────────────────────────────────────────┘
                  ↓
┌──────────────────────────────────────────┐
│      Domain Layer (Business Logic)       │
│  • Entities (Todo, Leave, Holiday)       │
│  • Value Objects (DateRange, Priority)   │
│  • Repository Interfaces                 │
│  • Domain Services                       │
│  • Business Rules & Validation           │
└──────────────────────────────────────────┘
                  ↑
┌──────────────────────────────────────────┐
│   Infrastructure Layer (Tech Details)    │
│  • Repository Implementations            │
│  • Database Models (SQLAlchemy)          │
│  • Database Session Management           │
└──────────────────────────────────────────┘
```

### Key Principles:

1. **Dependency Rule** - Dependencies point inward (towards domain)
2. **Domain Purity** - Domain layer has NO external dependencies
3. **Interface Segregation** - Small, focused interfaces
4. **Dependency Inversion** - High-level modules don't depend on low-level

For detailed architecture explanation, see [DDD.md](DDD.md).

---

## 📁 Project Structure

```
calendar_app/
│
├── app/
│   ├── main.py                      # FastAPI application entry point
│   │
│   ├── core/                        # Core configuration
│   │   ├── config.py                # Settings and environment variables
│   │   └── security.py              # JWT and password hashing
│   │
│   ├── domain/                      # Domain Layer (Pure Business Logic)
│   │   ├── entities/                # Business entities
│   │   │   ├── todo.py              # Todo entity (aggregate root)
│   │   │   ├── leave.py             # Leave entity (aggregate root)
│   │   │   ├── holiday.py           # Holiday entity
│   │   │   └── user.py              # User entity
│   │   ├── value_objects/           # Immutable value types
│   │   │   └── __init__.py          # Priority, Status, DateRange
│   │   ├── repositories/            # Repository interfaces (abstract)
│   │   │   └── __init__.py          # TodoRepository, LeaveRepository, etc.
│   │   ├── services/                # Domain services
│   │   │   └── __init__.py          # LeaveValidationService, etc.
│   │   └── exceptions.py            # Domain exceptions
│   │
│   ├── application/                 # Application Layer (Use Cases)
│   │   └── use_cases/               # Application services
│   │       ├── todo.py              # Todo use cases
│   │       ├── leave.py             # Leave use cases
│   │       ├── holiday.py           # Holiday use cases
│   │       └── calendar.py          # Calendar aggregation use cases
│   │
│   ├── infrastructure/              # Infrastructure Layer (Technical Details)
│   │   ├── db/
│   │   │   ├── base.py              # SQLAlchemy base
│   │   │   ├── session.py           # Database session management
│   │   │   └── models/              # SQLAlchemy ORM models
│   │   │       ├── todo.py          # TodoModel
│   │   │       ├── leave.py         # LeaveModel
│   │   │       ├── holiday.py       # HolidayModel
│   │   │       └── user.py          # UserModel
│   │   └── repositories/            # Repository implementations
│   │       ├── todo.py              # SQLAlchemyTodoRepository
│   │       ├── leave.py             # SQLAlchemyLeaveRepository
│   │       ├── holiday.py           # SQLAlchemyHolidayRepository
│   │       └── user.py              # SQLAlchemyUserRepository
│   │
│   └── api/                         # Presentation Layer (HTTP API)
│       ├── dependencies.py          # FastAPI dependencies (DI)
│       └── v1/
│           ├── routers/             # API route handlers
│           │   ├── auth.py          # Authentication endpoints
│           │   ├── todo.py          # Todo endpoints
│           │   ├── leave.py         # Leave endpoints
│           │   ├── holiday.py       # Holiday endpoints
│           │   └── calendar.py      # Calendar endpoints
│           └── schemas/             # Pydantic schemas (DTOs)
│               ├── auth.py          # Auth request/response models
│               ├── todo.py          # Todo request/response models
│               ├── leave.py         # Leave request/response models
│               └── holiday.py       # Holiday request/response models
│
├── tests/                           # Test suite
│
├── DDD.md                           # Detailed DDD explanation
├── README.md                        # This file
└── pyproject.toml                   # Poetry dependencies
```

---

## 🚀 Setup Instructions

### Prerequisites

- Python 3.11 or higher
- Poetry (recommended) or pip
- PostgreSQL (optional, SQLite works for local development)

### 1. Clone the Repository

```bash
git clone <repository-url>
cd calendar_app
```

### 2. Install Dependencies

#### Using Poetry (Recommended):

```bash
# Install Poetry if you haven't
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install
```

#### Using pip:

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
# Application
APP_NAME="Calendar Application"
DEBUG=true
ENVIRONMENT=development

# Database (SQLite for local development)
DATABASE_URL=sqlite+aiosqlite:///./calendar.db

# Or for PostgreSQL:
# DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/calendar_db

# Security
SECRET_KEY=your-secret-key-change-this-in-production-use-openssl-rand-hex-32
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
CORS_ORIGINS=["http://localhost:3000", "http://localhost:8000"]
```

### 4. Generate Secret Key

```bash
# Generate a secure secret key
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output to your `.env` file as `SECRET_KEY`.

---

## 🏃 Running the Application

### Start the Server

```bash
# Using Poetry
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or activate virtual environment first
poetry shell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Using pip/venv
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The application will:
1. Start on `http://localhost:8000`
2. Automatically create database tables on startup
3. Enable hot-reload for development

### Access the API

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

---

## 📚 API Documentation

The API is fully documented with OpenAPI/Swagger. Once the server is running, visit:

- **Interactive Docs**: http://localhost:8000/docs

### API Endpoints Overview

#### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get JWT token
- `GET /api/v1/auth/me` - Get current user info

#### Todos
- `POST /api/v1/todos` - Create todo
- `GET /api/v1/todos` - List user's todos
- `GET /api/v1/todos?status=completed` - Filter by status
- `PUT /api/v1/todos/{id}` - Update todo
- `POST /api/v1/todos/{id}/complete` - Mark as completed
- `DELETE /api/v1/todos/{id}` - Delete todo

#### Leaves
- `POST /api/v1/leaves` - Request leave
- `GET /api/v1/leaves` - List user's leaves
- `POST /api/v1/leaves/{id}/approve` - Approve leave (admin)
- `POST /api/v1/leaves/{id}/reject` - Reject leave (admin)
- `POST /api/v1/leaves/{id}/cancel` - Cancel leave

#### Holidays
- `POST /api/v1/holidays` - Create holiday (admin)
- `GET /api/v1/holidays?year=2024` - Get holidays by year
- `GET /api/v1/holidays?year=2024&month=12` - Get holidays by month
- `PUT /api/v1/holidays/{id}` - Update holiday (admin)
- `DELETE /api/v1/holidays/{id}` - Delete holiday (admin)

#### Calendar
- `GET /api/v1/calendar/monthly?year=2024&month=12` - Monthly view
- `GET /api/v1/calendar/weekly?start_date=2024-12-01` - Weekly view
- `GET /api/v1/calendar/daily?target_date=2024-12-15` - Daily view

---

## 🧪 Example API Requests

### 1. Register a User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePassword123",
    "full_name": "John Doe"
  }'
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePassword123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

### 3. Create a Todo

```bash
curl -X POST "http://localhost:8000/api/v1/todos" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete project documentation",
    "description": "Write comprehensive README and DDD docs",
    "due_date": "2024-12-31",
    "priority": "high"
  }'
```

### 4. Request Leave

```bash
curl -X POST "http://localhost:8000/api/v1/leaves" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "start_date": "2024-12-20",
    "end_date": "2024-12-24",
    "leave_type": "annual",
    "reason": "Holiday vacation"
  }'
```

### 5. Get Monthly Calendar

```bash
curl -X GET "http://localhost:8000/api/v1/calendar/monthly?year=2024&month=12" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 6. Create Holiday (Admin)

```bash
curl -X POST "http://localhost:8000/api/v1/holidays" \
  -H "Authorization: Bearer ADMIN_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Year",
    "holiday_date": "2025-01-01",
    "description": "New Year Day",
    "is_recurring": true
  }'
```

---

## 🧪 Testing

### Run Tests

```bash
# Using Poetry
poetry run pytest

# With coverage
poetry run pytest --cov=app --cov-report=html

# Run specific test file
poetry run pytest tests/test_todo.py -v
```

### Test Structure

```
tests/
├── conftest.py              # Test fixtures
├── test_domain/             # Domain layer tests
│   ├── test_entities.py     # Entity business logic tests
│   ├── test_value_objects.py
│   └── test_services.py
├── test_application/        # Use case tests
│   ├── test_todo_use_cases.py
│   └── test_leave_use_cases.py
└── test_api/                # API integration tests
    ├── test_auth.py
    ├── test_todo_routes.py
    └── test_calendar_routes.py
```

---

## 🔮 Future Improvements

### Short Term
- [ ] Add proper alembic migrations
- [ ] Implement comprehensive test suite
- [ ] Add request rate limiting
- [ ] Implement logging with structured logs
- [ ] Add health check endpoint with database connectivity
- [ ] Docker and docker-compose setup
- [ ] CI/CD pipeline configuration

### Medium Term
- [ ] Email notifications for leave approvals
- [ ] Recurring todos
- [ ] Todo categories/tags
- [ ] Leave balance tracking per user
- [ ] Calendar export (iCal format)
- [ ] Webhook support for external integrations
- [ ] GraphQL API alongside REST

### Long Term
- [ ] Multi-tenancy support
- [ ] Event sourcing for audit trail
- [ ] CQRS pattern for read/write separation
- [ ] Real-time updates with WebSockets
- [ ] Mobile app integration
- [ ] Advanced reporting and analytics
- [ ] Microservices architecture migration

### Performance Optimizations
- [ ] Implement caching (Redis)
- [ ] Add database query optimization
- [ ] Implement pagination for list endpoints
- [ ] Add background job processing (Celery)

### Security Enhancements
- [ ] Refresh token mechanism
- [ ] Two-factor authentication (2FA)
- [ ] API key authentication for integrations
- [ ] Rate limiting per user
- [ ] Audit logging for sensitive operations

---

## 📖 Additional Documentation

- **[DDD.md](DDD.md)** - Comprehensive Domain-Driven Design explanation with file-by-file breakdown
- **API Documentation** - Available at `/docs` when running the application
- **OpenAPI Spec** - Available at `/openapi.json`

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Follow the existing code structure and DDD patterns
4. Write tests for new features
5. Ensure all tests pass
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License.

---

## 👥 Authors

- **Your Team** - Initial work

---

## 🙏 Acknowledgments

- FastAPI for the excellent async web framework
- Domain-Driven Design community
- Clean Architecture principles by Robert C. Martin
- All contributors and users of this project

---

## 📞 Support

For questions or issues:
- Open an issue on GitHub
- Contact the development team
- Check the documentation in `DDD.md`

---

**Built with ❤️ using Domain-Driven Design and Clean Architecture principles**

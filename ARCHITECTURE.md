# Architecture Documentation

## System Architecture Overview

This document provides detailed architectural diagrams and explanations for the Calendar Application.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                             │
│  (Web Browser, Mobile App, API Consumer)                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP/REST
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   FastAPI    │  │   Pydantic   │  │     JWT      │          │
│  │   Routers    │  │   Schemas    │  │     Auth     │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Use Cases
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   APPLICATION LAYER                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Use Cases (Business Workflows)               │  │
│  │  • CreateTodoUseCase      • ApproveLeaveUseCase          │  │
│  │  • RequestLeaveUseCase    • GetCalendarViewUseCase       │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Domain Interfaces
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      DOMAIN LAYER                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Entities   │  │    Value     │  │  Repository  │          │
│  │  • Todo      │  │   Objects    │  │  Interfaces  │          │
│  │  • Leave     │  │  • Priority  │  │  (Abstract)  │          │
│  │  • Holiday   │  │  • DateRange │  │              │          │
│  │  • User      │  │  • Status    │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│  ┌──────────────┐  ┌──────────────┐                            │
│  │   Domain     │  │   Business   │                            │
│  │   Services   │  │  Exceptions  │                            │
│  └──────────────┘  └──────────────┘                            │
└─────────────────────────────────────────────────────────────────┘
                              ▲
                              │ Implements Interfaces
                              │
┌─────────────────────────────────────────────────────────────────┐
│                  INFRASTRUCTURE LAYER                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  SQLAlchemy  │  │  Repository  │  │   Database   │          │
│  │    Models    │  │ Implementa-  │  │   Session    │          │
│  │              │  │    tions     │  │  Management  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │    PostgreSQL   │
                    │    or SQLite    │
                    └─────────────────┘
```

## Request Flow: Creating a Todo

```
┌─────────┐
│ Client  │
└─────────┘
     │
     │ POST /api/v1/todos
     │ Authorization: Bearer <token>
     │ Body: { "title": "Task", "priority": "high" }
     │
     ▼
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Router                        │
│  • Validate JWT token                                   │
│  • Extract current user                                 │
│  • Validate request body (Pydantic)                     │
└─────────────────────────────────────────────────────────┘
     │
     │ Dependency Injection provides:
     │ - current_user: User
     │ - use_case: CreateTodoUseCase
     │
     ▼
┌─────────────────────────────────────────────────────────┐
│              CreateTodoUseCase                           │
│  1. Create domain entity: todo = Todo(...)              │
│  2. Call repository: repository.save(todo)              │
└─────────────────────────────────────────────────────────┘
     │
     │ Interface call
     │
     ▼
┌─────────────────────────────────────────────────────────┐
│         SQLAlchemyTodoRepository                         │
│  1. Convert domain entity → database model              │
│  2. Execute INSERT/UPDATE query                         │
│  3. Convert database model → domain entity              │
│  4. Return domain entity                                │
└─────────────────────────────────────────────────────────┘
     │
     │ Database operation
     │
     ▼
┌─────────────────────────────────────────────────────────┐
│                    PostgreSQL/SQLite                     │
│  INSERT INTO todos (id, title, priority, ...) VALUES ... │
└─────────────────────────────────────────────────────────┘
     │
     │ Domain entity returned up the stack
     │
     ▼
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Router                        │
│  • Convert domain entity → TodoResponse (Pydantic)      │
│  • Serialize to JSON                                    │
│  • Return HTTP 201 Created                              │
└─────────────────────────────────────────────────────────┘
     │
     ▼
┌─────────┐
│ Client  │  Receives: { "id": "...", "title": "Task", ... }
└─────────┘
```

## Dependency Flow (Clean Architecture)

```
The Dependency Rule: Dependencies only point INWARD

┌─────────────────────────────────────────────────────────┐
│                   Presentation Layer                     │
│                   (FastAPI Routers)                      │
│                                                          │
│  Dependencies:                                           │
│  • Application Layer (Use Cases)                        │
│  • Pydantic (framework - allowed in presentation)       │
└─────────────────────────────────────────────────────────┘
                       │
                       │ depends on
                       ▼
┌─────────────────────────────────────────────────────────┐
│                  Application Layer                       │
│                     (Use Cases)                          │
│                                                          │
│  Dependencies:                                           │
│  • Domain Layer (Entities, Repository Interfaces)       │
│  • NO framework dependencies                            │
└─────────────────────────────────────────────────────────┘
                       │
                       │ depends on
                       ▼
┌─────────────────────────────────────────────────────────┐
│                    Domain Layer                          │
│        (Entities, Value Objects, Interfaces)             │
│                                                          │
│  Dependencies:                                           │
│  • NONE - Pure Python business logic                    │
│  • No FastAPI, No SQLAlchemy, No frameworks             │
└─────────────────────────────────────────────────────────┘
                       ▲
                       │ implements
                       │
┌─────────────────────────────────────────────────────────┐
│                Infrastructure Layer                      │
│           (Repository Implementations)                   │
│                                                          │
│  Dependencies:                                           │
│  • Domain Layer (implements interfaces)                 │
│  • SQLAlchemy (framework - allowed in infrastructure)   │
└─────────────────────────────────────────────────────────┘

Note: Infrastructure implements domain interfaces but domain
      doesn't know about infrastructure (Dependency Inversion)
```

## Domain Model: Entity Relationships

```
┌─────────────────────────────────────────────────────────┐
│                      User (Entity)                       │
│  • id: UUID                                             │
│  • email: str                                           │
│  • hashed_password: str                                 │
│  • is_admin: bool                                       │
│  • is_active: bool                                      │
└─────────────────────────────────────────────────────────┘
           │                    │                    │
           │ owns               │ owns               │ creates
           │                    │                    │
           ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│ Todo (Aggregate)│  │Leave (Aggregate)│  │Holiday (Entity) │
│ • id: UUID      │  │ • id: UUID      │  │ • id: UUID      │
│ • title: str    │  │ • user_id: UUID │  │ • name: str     │
│ • description   │  │ • date_range ───┼──│ • date: date    │
│ • due_date      │  │ • leave_type    │  │ • recurring     │
│ • priority ─────┼──│ • status ───────┼──└─────────────────┘
│ • status ───────┼──│ • reason        │
│ • user_id: UUID │  │ • approved_by   │  Value Objects:
└─────────────────┘  └─────────────────┘  ┌─────────────────┐
                              │            │ DateRange       │
      Value Objects:          └───────────▶│ • start_date    │
┌─────────────────┐                        │ • end_date      │
│ Priority (Enum) │                        │ + overlaps()    │
│ • LOW           │                        └─────────────────┘
│ • MEDIUM        │                        ┌─────────────────┐
│ • HIGH          │                        │ Priority (Enum) │
│ • URGENT        │                        └─────────────────┘
└─────────────────┘                        ┌─────────────────┐
┌─────────────────┐                        │ TodoStatus      │
│ TodoStatus      │                        │ LeaveStatus     │
│ • PENDING       │                        │ LeaveType       │
│ • IN_PROGRESS   │                        └─────────────────┘
│ • COMPLETED     │
│ • CANCELLED     │
└─────────────────┘
```

## Leave Approval Workflow

```
┌─────────────────────────────────────────────────────────┐
│               Leave Request Lifecycle                    │
└─────────────────────────────────────────────────────────┘

     [User Creates Leave Request]
                │
                ▼
         ┌─────────────┐
         │   PENDING   │◀─────────────┐
         └─────────────┘               │
            │       │                  │ (Business Rule:
            │       │                  │  Cannot overlap
     Admin  │       │  User            │  with existing)
  Approves  │       │  Cancels         │
            │       │                  │
            ▼       ▼                  │
    ┌─────────┐  ┌─────────┐          │
    │APPROVED │  │CANCELLED│          │
    └─────────┘  └─────────┘          │
            │                          │
     User   │                          │
   Cancels  │                          │
            ▼                          │
       ┌─────────┐                     │
       │CANCELLED│                     │
       └─────────┘                     │
                                       │
    Admin Rejects ─────────────────────┘
         │
         ▼
    ┌─────────┐
    │REJECTED │
    └─────────┘

Business Rules:
1. Only PENDING leaves can be approved/rejected
2. Only PENDING or APPROVED leaves can be cancelled
3. Only the leave owner can cancel their leave
4. Only admins can approve/reject leaves
5. Cannot request overlapping leave dates
```

## Calendar Aggregation Flow

```
┌─────────────────────────────────────────────────────────┐
│         Calendar View Request (Monthly)                  │
│         GET /calendar/monthly?year=2024&month=12         │
└─────────────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│           GetMonthlyCalendarUseCase                      │
│  1. Calculate date range (Dec 1-31)                     │
│  2. Fetch data from three repositories                  │
└─────────────────────────────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│TodoRepo     │ │LeaveRepo    │ │HolidayRepo  │
│find_by_date │ │find_by_date │ │find_by_date │
└─────────────┘ └─────────────┘ └─────────────┘
        │              │              │
        └──────────────┼──────────────┘
                       │
                       ▼ All entities fetched
┌─────────────────────────────────────────────────────────┐
│       CalendarAggregationService (Domain Service)        │
│  • For each day in month:                               │
│    - Filter todos due on that day                       │
│    - Filter leaves that include that day                │
│    - Filter holidays on that day                        │
│  • Build unified calendar structure                     │
└─────────────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│                   Response                               │
│  {                                                       │
│    "year": 2024,                                        │
│    "month": 12,                                         │
│    "days": [                                            │
│      {                                                  │
│        "date": "2024-12-01",                            │
│        "todos": [...],                                  │
│        "leaves": [...],                                 │
│        "holidays": [...]                                │
│      },                                                 │
│      ...                                                │
│    ]                                                    │
│  }                                                       │
└─────────────────────────────────────────────────────────┘
```

## Dependency Injection Flow

```
┌─────────────────────────────────────────────────────────┐
│                      main.py                             │
│  • Creates FastAPI app                                  │
│  • Registers routers                                    │
│  • No dependency construction here                      │
└─────────────────────────────────────────────────────────┘
                       │
                       │ includes
                       ▼
┌─────────────────────────────────────────────────────────┐
│                  todo.py (Router)                        │
│                                                          │
│  @router.post("/")                                      │
│  async def create_todo(                                 │
│      todo_data: TodoCreate,                             │
│      current_user: CurrentUser,          ◀── Dependency │
│      use_case: CreateTodoUseCase = Depends(...)  ◀──┐   │
│  ):                                                  │   │
│      todo = await use_case.execute(...)             │   │
│      return TodoResponse.from_entity(todo)          │   │
└─────────────────────────────────────────────────────┼───┘
                                                      │
                                                      │
                       ┌──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│              dependencies.py                             │
│                                                          │
│  def get_todo_repository(                               │
│      db: AsyncSession = Depends(get_db)  ◀──────┐       │
│  ) -> TodoRepository:                            │       │
│      return SQLAlchemyTodoRepository(db)         │       │
│                                                  │       │
│  def get_create_todo_use_case(                  │       │
│      repo: TodoRepository = Depends(get_todo_repository) │
│  ) -> CreateTodoUseCase:                         │       │
│      return CreateTodoUseCase(repo)              │       │
│                                                  │       │
│  def get_db() -> AsyncSession:  ◀────────────────┘       │
│      # Yields database session                          │
└─────────────────────────────────────────────────────────┘

The chain of dependencies:
1. get_db() → AsyncSession
2. get_todo_repository(db) → SQLAlchemyTodoRepository
3. get_create_todo_use_case(repo) → CreateTodoUseCase
4. Router receives CreateTodoUseCase ready to use
```

## Security Flow: JWT Authentication

```
┌─────────────────────────────────────────────────────────┐
│                  User Registration                       │
│  POST /auth/register                                    │
│  Body: { "email": "...", "password": "..." }            │
└─────────────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│  1. Hash password with bcrypt                           │
│  2. Create User entity                                  │
│  3. Save to database                                    │
│  4. Return user info (no password)                      │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                       User Login                         │
│  POST /auth/login                                       │
│  Body: { "email": "...", "password": "..." }            │
└─────────────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│  1. Find user by email                                  │
│  2. Verify password (bcrypt)                            │
│  3. Create JWT token:                                   │
│     - Payload: { "sub": user_id, "exp": timestamp }    │
│     - Sign with SECRET_KEY                              │
│  4. Return: { "access_token": "...", "type": "bearer" } │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│              Protected Endpoint Request                  │
│  GET /todos                                             │
│  Headers: Authorization: Bearer <token>                 │
└─────────────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│                 get_current_user()                       │
│  1. Extract token from Authorization header             │
│  2. Decode JWT token                                    │
│  3. Verify signature with SECRET_KEY                    │
│  4. Check expiration                                    │
│  5. Get user_id from payload                            │
│  6. Fetch user from database                            │
│  7. Verify user is active                               │
│  8. Return User entity                                  │
└─────────────────────────────────────────────────────────┘
                       │
                       ▼ User available in route
┌─────────────────────────────────────────────────────────┐
│  Router can now access current_user                     │
│  • user.id - for filtering user's data                  │
│  • user.is_admin - for authorization checks             │
└─────────────────────────────────────────────────────────┘
```

## Database Schema (Simplified)

```sql
┌─────────────────────────────────────────────────────────┐
│                         users                            │
├─────────────────────────────────────────────────────────┤
│ id               UUID PRIMARY KEY                        │
│ email            VARCHAR(255) UNIQUE NOT NULL           │
│ hashed_password  VARCHAR(255) NOT NULL                  │
│ full_name        VARCHAR(200)                           │
│ is_active        BOOLEAN DEFAULT TRUE                   │
│ is_admin         BOOLEAN DEFAULT FALSE                  │
│ created_at       TIMESTAMP                              │
│ updated_at       TIMESTAMP                              │
└─────────────────────────────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│     todos     │ │    leaves     │ │   holidays    │
├───────────────┤ ├───────────────┤ ├───────────────┤
│ id UUID PK    │ │ id UUID PK    │ │ id UUID PK    │
│ title         │ │ start_date    │ │ name          │
│ description   │ │ end_date      │ │ holiday_date  │
│ due_date      │ │ leave_type    │ │ description   │
│ priority      │ │ status        │ │ is_recurring  │
│ status        │ │ reason        │ │ created_at    │
│ completed_at  │ │ approved_by   │ │ created_by FK │
│ user_id FK    │ │ approved_at   │ └───────────────┘
│ created_at    │ │ user_id FK    │
│ updated_at    │ │ created_at    │
└───────────────┘ │ updated_at    │
                  └───────────────┘
```

## Conclusion

This architecture ensures:

1. **Testability** - Each layer can be tested independently
2. **Maintainability** - Clear boundaries and responsibilities
3. **Scalability** - Can grow without breaking existing code
4. **Flexibility** - Easy to swap implementations
5. **Domain Focus** - Business logic is central and pure

The key is the **Dependency Rule**: Dependencies always point inward toward the domain, never outward.

# Domain-Driven Design (DDD) Documentation

## Table of Contents
1. [What is Domain-Driven Design?](#what-is-domain-driven-design)
2. [DDD Core Concepts](#ddd-core-concepts)
3. [Architecture Layers](#architecture-layers)
4. [Bounded Contexts](#bounded-contexts)
5. [File-by-File Explanation](#file-by-file-explanation)
6. [Dependency Flow](#dependency-flow)
7. [Benefits of This Architecture](#benefits-of-this-architecture)

---

## What is Domain-Driven Design?

**Domain-Driven Design (DDD)** is a software development approach that focuses on modeling software to match a domain according to input from domain experts. The goal is to create a ubiquitous language between developers and domain experts, and to structure the codebase in a way that reflects the business domain.

### Key Principles:
1. **Focus on the Core Domain** - The most important business logic deserves the most attention
2. **Ubiquitous Language** - Use the same terminology in code as domain experts use in conversation
3. **Bounded Contexts** - Divide large domains into smaller, manageable contexts
4. **Layered Architecture** - Separate concerns into distinct layers
5. **Domain Model** - Place business logic in domain entities, not in services or controllers

---

## DDD Core Concepts

### 1. Entity
**Definition**: An object defined by its identity rather than its attributes.

**Characteristics**:
- Has a unique identifier (ID)
- Can change attributes over time
- Maintains identity throughout lifecycle
- Contains business logic

**Example in this project**: 
- `Todo` - A task identified by its UUID, can be updated, completed, or cancelled
- `Leave` - A leave request with a unique ID that can be approved/rejected
- `User` - A user with a unique email and ID

### 2. Value Object
**Definition**: An immutable object defined by its attributes, not identity.

**Characteristics**:
- No unique identifier
- Immutable (cannot be changed after creation)
- Compared by value, not reference
- Can be freely replaced

**Example in this project**:
- `DateRange` - Represents a period from start_date to end_date
- `Priority` - Enum representing task priority (LOW, MEDIUM, HIGH, URGENT)
- `TodoStatus`, `LeaveStatus` - Enums representing state

### 3. Aggregate
**Definition**: A cluster of related entities and value objects treated as a single unit.

**Characteristics**:
- Has an Aggregate Root (the main entity)
- Controls access to entities within the aggregate
- Enforces business invariants
- Transaction boundary

**Example in this project**:
- `Todo` is an aggregate root (no child entities in this simple case)
- `Leave` is an aggregate root containing `DateRange` value object
- All modifications go through the aggregate root

### 4. Aggregate Root
**Definition**: The main entity in an aggregate that external objects reference.

**Characteristics**:
- Entry point for all operations on the aggregate
- Enforces invariants across the aggregate
- Only entity in aggregate accessible from outside

**Example in this project**:
- `Todo` - Only todos can modify their own state
- `Leave` - Only leave can approve/reject itself (through methods)

### 5. Repository
**Definition**: An interface for accessing aggregates, abstracting data persistence.

**Characteristics**:
- Interface defined in domain layer
- Implementation in infrastructure layer
- Provides collection-like interface
- Hides database details from domain

**Example in this project**:
```python
# Domain layer - Interface
class TodoRepository(ABC):
    async def save(self, entity: Todo) -> Todo: ...
    async def get_by_id(self, id: UUID) -> Optional[Todo]: ...

# Infrastructure layer - Implementation
class SQLAlchemyTodoRepository(TodoRepository):
    # Actual database operations using SQLAlchemy
```

### 6. Domain Service
**Definition**: Operations that don't naturally belong to an entity.

**Characteristics**:
- Stateless
- Contains domain logic spanning multiple entities
- Named after activities/operations

**Example in this project**:
- `LeaveValidationService` - Validates leave overlaps across multiple Leave entities
- `CalendarAggregationService` - Aggregates todos, leaves, holidays

### 7. Application Service (Use Case)
**Definition**: Coordinates application tasks by orchestrating domain objects.

**Characteristics**:
- Thin layer that delegates to domain
- Handles transactions
- No business logic (only orchestration)
- Entry point from presentation layer

**Example in this project**:
- `CreateTodoUseCase` - Orchestrates todo creation
- `ApproveLeaveUseCase` - Orchestrates leave approval workflow

### 8. Bounded Context
**Definition**: An explicit boundary within which a domain model is defined.

**Characteristics**:
- Clear boundaries
- Consistent ubiquitous language within
- Can have different models for same concept in different contexts

**Example in this project**:
- **Calendar Context** - Todos, Leaves, Holidays
- **User Context** - User authentication and identity

---

## Architecture Layers

This application follows **Clean Architecture** with DDD principles:

```
┌─────────────────────────────────────────────┐
│         Presentation Layer (FastAPI)        │
│  ┌─────────────────────────────────────┐   │
│  │  Routers  │  Schemas  │  Dependencies│   │
│  └─────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────┐
│         Application Layer (Use Cases)        │
│  ┌─────────────────────────────────────┐   │
│  │     Use Cases (Application Services) │   │
│  └─────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────┐
│           Domain Layer (Pure Logic)          │
│  ┌─────────────────────────────────────┐   │
│  │ Entities │ Value Objects │ Services  │   │
│  │ Repositories (Interfaces) │ Exceptions│   │
│  └─────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
                    ▲
                    │
┌─────────────────────────────────────────────┐
│      Infrastructure Layer (Adapters)         │
│  ┌─────────────────────────────────────┐   │
│  │ DB Models │ Repository Implementations│   │
│  │ Database Session │ External Services  │   │
│  └─────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
```

### Layer 1: Domain Layer (Core)
**Purpose**: Contains pure business logic with no external dependencies.

**Location**: `app/domain/`

**Contents**:
- Entities (business objects with identity)
- Value Objects (immutable value types)
- Repository Interfaces (contracts for data access)
- Domain Services (domain logic spanning multiple entities)
- Domain Exceptions (business rule violations)

**Rules**:
- ✅ NO dependencies on other layers
- ✅ NO framework dependencies (FastAPI, SQLAlchemy)
- ✅ Pure Python business logic
- ✅ Testable without database or web framework

### Layer 2: Application Layer (Use Cases)
**Purpose**: Orchestrates business workflows using domain objects.

**Location**: `app/application/`

**Contents**:
- Use Cases (application services)
- Application-specific logic
- Transaction boundaries

**Rules**:
- ✅ Depends on Domain Layer only
- ✅ Orchestrates entities and repositories
- ✅ NO business logic (delegates to domain)
- ✅ NO framework-specific code

### Layer 3: Infrastructure Layer (Adapters)
**Purpose**: Implements technical concerns and external dependencies.

**Location**: `app/infrastructure/`

**Contents**:
- Database models (SQLAlchemy)
- Repository implementations
- Database session management
- External service integrations

**Rules**:
- ✅ Implements domain repository interfaces
- ✅ Contains framework-specific code
- ✅ Depends on Domain Layer (interfaces)
- ✅ Translates between domain and database

### Layer 4: Presentation Layer (Web)
**Purpose**: Handles HTTP requests/responses and user interaction.

**Location**: `app/api/`

**Contents**:
- FastAPI routers (controllers)
- Pydantic schemas (request/response models)
- Dependencies (dependency injection)
- API documentation

**Rules**:
- ✅ Depends on Application Layer (use cases)
- ✅ Handles HTTP concerns only
- ✅ Converts between DTOs and domain objects
- ✅ NO business logic

---

## Bounded Contexts

### Calendar Context
**Responsibilities**:
- Todo management
- Leave management
- Holiday management
- Calendar aggregation

**Entities**:
- Todo
- Leave
- Holiday

**Aggregates**:
- Todo (root: Todo)
- Leave (root: Leave)
- Holiday (root: Holiday)

### User Context
**Responsibilities**:
- User authentication
- User identity management

**Entities**:
- User

---

## File-by-File Explanation

### Core Configuration (`app/core/`)

#### `config.py`
**Purpose**: Centralized configuration management using Pydantic Settings.

**Responsibility**:
- Load environment variables
- Provide type-safe configuration
- Database URL, JWT settings, CORS origins

**Why it exists**: Single source of truth for all configuration, following 12-factor app principles.

#### `security.py`
**Purpose**: Security utilities for authentication.

**Responsibility**:
- Password hashing (bcrypt)
- JWT token creation and verification
- Token decoding

**Why it exists**: Separates security concerns from business logic, reusable across the application.

---

### Domain Layer (`app/domain/`)

#### `domain/exceptions.py`
**Purpose**: Domain-specific exceptions representing business rule violations.

**Responsibility**:
- Define domain errors (EntityNotFoundError, OverlappingLeaveError, etc.)
- Provide meaningful error messages

**Why it exists**: Business rules violations should be explicit and typed, not generic exceptions.

**Example**:
```python
class OverlappingLeaveError(DomainException):
    """Raised when leave dates overlap with existing leave."""
```

#### `domain/value_objects/__init__.py`
**Purpose**: Define immutable value objects used across entities.

**Contents**:
- `Priority` - Todo priority enum
- `TodoStatus`, `LeaveStatus` - Status enums
- `DateRange` - Value object for date ranges
- `EmailAddress` - Value object for validated emails

**Why it exists**: Value objects encapsulate validation and business rules, are immutable, and can be reused.

**Example**:
```python
@dataclass(frozen=True)
class DateRange:
    start_date: date
    end_date: date
    
    def overlaps_with(self, other: "DateRange") -> bool:
        # Business logic for overlap detection
```

#### `domain/entities/todo.py`
**Purpose**: Todo entity - represents a task/todo item.

**Responsibility**:
- Maintain todo identity and state
- Enforce business rules (can't complete cancelled todo)
- Provide methods for state transitions

**Why it exists**: Encapsulates all todo-related business logic in one place.

**Key Methods**:
- `complete()` - Mark as completed (with validation)
- `cancel()` - Cancel the todo
- `update_details()` - Update attributes (with validation)
- `is_overdue()` - Business logic to check if overdue

#### `domain/entities/leave.py`
**Purpose**: Leave entity - represents a leave request.

**Responsibility**:
- Manage leave lifecycle (pending → approved/rejected)
- Enforce approval workflow
- Validate leave overlaps

**Why it exists**: Leave has complex business rules that belong in the entity.

**Key Methods**:
- `approve()` - Approve leave (only if pending)
- `reject()` - Reject leave with reason
- `cancel()` - User cancels their leave
- `overlaps_with()` - Check overlap with another leave

#### `domain/entities/holiday.py`
**Purpose**: Holiday entity - represents a public holiday.

**Responsibility**:
- Store holiday information
- Query capabilities (is_in_year, is_upcoming)

**Why it exists**: Simpler than Leave/Todo but still has identity and domain logic.

#### `domain/entities/user.py`
**Purpose**: User entity - represents a system user.

**Responsibility**:
- User identity and authentication data
- User permissions (is_admin)
- Account lifecycle (activate/deactivate)

**Why it exists**: Part of User bounded context, manages user identity.

#### `domain/repositories/__init__.py`
**Purpose**: Repository interfaces (abstract base classes).

**Responsibility**:
- Define contracts for data access
- No implementation details
- Used by application layer

**Why it exists**: **Dependency Inversion Principle** - Domain defines what it needs, infrastructure implements it.

**Example**:
```python
class TodoRepository(ABC):
    @abstractmethod
    async def save(self, entity: Todo) -> Todo: ...
    
    @abstractmethod
    async def get_by_id(self, id: UUID) -> Optional[Todo]: ...
```

**Critical**: These are INTERFACES only, defined in the domain. The actual implementation is in infrastructure.

#### `domain/services/__init__.py`
**Purpose**: Domain services for logic spanning multiple entities.

**Contents**:
- `LeaveValidationService` - Validates leave overlaps
- `CalendarAggregationService` - Aggregates calendar items

**Why it exists**: Some business logic doesn't fit naturally in a single entity.

**Example**:
```python
class LeaveValidationService:
    @staticmethod
    def validate_no_overlapping_leaves(
        new_leave_range: DateRange,
        existing_leaves: List[Leave]
    ) -> None:
        # Domain logic checking overlaps
```

---

### Application Layer (`app/application/`)

#### `application/use_cases/todo.py`
**Purpose**: Use cases for todo management.

**Contents**:
- `CreateTodoUseCase`
- `UpdateTodoUseCase`
- `CompleteTodoUseCase`
- `DeleteTodoUseCase`
- `GetUserTodosUseCase`

**Responsibility**:
- Orchestrate domain objects
- Handle transaction boundaries
- Coordinate between repositories and entities

**Why it exists**: Separates application workflows from HTTP layer, reusable, testable.

**Example**:
```python
class CreateTodoUseCase:
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository
    
    async def execute(self, user_id, title, ...) -> Todo:
        todo = Todo(...)  # Create domain entity
        return await self.todo_repository.save(todo)
```

**Note**: Use cases depend on repository INTERFACES (from domain), not implementations.

#### `application/use_cases/leave.py`
**Purpose**: Use cases for leave management.

**Contents**:
- `RequestLeaveUseCase` - Request new leave
- `ApproveLeaveUseCase` - Approve leave (admin only)
- `RejectLeaveUseCase` - Reject leave
- `CancelLeaveUseCase` - Cancel leave

**Responsibility**:
- Coordinate leave workflow
- Check for overlapping leaves using domain service
- Enforce authorization rules

**Example**:
```python
class RequestLeaveUseCase:
    async def execute(self, user_id, start_date, end_date, ...):
        # Check for overlaps
        existing = await self.repository.find_overlapping_leaves(...)
        
        # Use domain service for validation
        self.validation_service.validate_no_overlapping_leaves(...)
        
        # Create and save
        leave = Leave(...)
        return await self.repository.save(leave)
```

#### `application/use_cases/holiday.py`
**Purpose**: Use cases for holiday management.

**Contents**:
- `CreateHolidayUseCase` (admin only)
- `UpdateHolidayUseCase`
- `DeleteHolidayUseCase`
- `GetHolidaysByYearUseCase`
- `GetHolidaysByMonthUseCase`

#### `application/use_cases/calendar.py`
**Purpose**: Use cases for calendar aggregation.

**Contents**:
- `GetMonthlyCalendarUseCase` - Aggregate month view
- `GetWeeklyCalendarUseCase` - Aggregate week view
- `GetDailyCalendarUseCase` - Aggregate day view

**Responsibility**:
- Fetch data from multiple repositories
- Use domain service to aggregate
- Return unified calendar view

**Why it exists**: Calendar view needs data from multiple aggregates, coordination belongs in application layer.

---

### Infrastructure Layer (`app/infrastructure/`)

#### `infrastructure/db/base.py`
**Purpose**: SQLAlchemy base configuration.

**Contents**:
- `Base` - Declarative base for all models
- `TimestampMixin` - created_at, updated_at
- `UUIDMixin` - UUID primary key

**Why it exists**: Shared database model infrastructure, DRY principle.

#### `infrastructure/db/session.py`
**Purpose**: Database session management.

**Responsibility**:
- Create async engine
- Provide session factory
- `get_db()` dependency for FastAPI
- `init_db()` for table creation

**Why it exists**: Centralized database connection management.

#### `infrastructure/db/models/todo.py`
**Purpose**: SQLAlchemy ORM model for Todo.

**Responsibility**:
- Map Todo entity to database table
- Define columns, types, indexes
- **NOT** business logic (that's in domain entity)

**Why it exists**: Infrastructure concern - how to store Todo in PostgreSQL/SQLite.

**Critical Distinction**:
- `TodoModel` (infrastructure) - Database representation
- `Todo` (domain) - Business entity

#### `infrastructure/db/models/leave.py`, `holiday.py`, `user.py`
**Purpose**: SQLAlchemy models for other entities.

**Same pattern**: Database representation only, no business logic.

#### `infrastructure/repositories/todo.py`
**Purpose**: Implement TodoRepository interface.

**Responsibility**:
- Convert between domain entities and database models
- Execute database queries
- Implement all repository interface methods

**Why it exists**: **Dependency Inversion** - implements the interface defined in domain.

**Key Methods**:
- `_to_entity()` - Convert DB model → domain entity
- `_to_model()` - Convert domain entity → DB model
- `save()`, `get_by_id()`, `find_by_user_id()` - Implement interface

**Example**:
```python
class SQLAlchemyTodoRepository(TodoRepository):
    def _to_entity(self, model: TodoModel) -> Todo:
        return Todo(
            id=UUID(model.id),
            title=model.title,
            # ... map all fields
        )
    
    async def save(self, entity: Todo) -> Todo:
        # Convert to model, save to DB, convert back
```

#### `infrastructure/repositories/leave.py`, `holiday.py`, `user.py`
**Purpose**: Implement repository interfaces for other entities.

**Same pattern**: Convert between domain and database, execute queries.

---

### Presentation Layer (`app/api/`)

#### `api/dependencies.py`
**Purpose**: FastAPI dependency injection setup.

**Responsibility**:
- Provide repository instances
- Provide use case instances
- Handle JWT authentication
- Extract current user from token

**Why it exists**: Dependency Injection pattern - compose objects, inject into routes.

**Example**:
```python
def get_todo_repository(db: AsyncSession = Depends(get_db)):
    return SQLAlchemyTodoRepository(db)

def get_create_todo_use_case(
    repo: TodoRepository = Depends(get_todo_repository)
):
    return CreateTodoUseCase(repo)
```

**Benefits**: 
- Testable (can inject mocks)
- Clean (routes don't construct objects)
- Follows Hollywood Principle (don't call us, we'll call you)

#### `api/v1/schemas/todo.py`
**Purpose**: Pydantic schemas for Todo API.

**Contents**:
- `TodoCreate` - Request body for creating todo
- `TodoUpdate` - Request body for updating todo
- `TodoResponse` - Response model

**Responsibility**:
- API input validation
- API response serialization
- OpenAPI documentation

**Why it exists**: Presentation layer DTOs, separate from domain entities.

**Example**:
```python
class TodoCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: Optional[str] = None
    # ... validation rules

class TodoResponse(BaseModel):
    id: UUID
    title: str
    status: TodoStatus
    # ... all fields for response
```

#### `api/v1/schemas/leave.py`, `holiday.py`, `auth.py`
**Purpose**: Pydantic schemas for other endpoints.

**Same pattern**: Request/response models, validation.

#### `api/v1/routers/todo.py`
**Purpose**: FastAPI routes for Todo operations.

**Responsibility**:
- Define HTTP endpoints
- Extract request data
- Call use cases
- Convert domain entities to responses
- Handle exceptions

**Why it exists**: HTTP interface to the application.

**Example**:
```python
@router.post("/", response_model=TodoResponse)
async def create_todo(
    todo_data: TodoCreate,
    current_user: CurrentUser,
    use_case: CreateTodoUseCase = Depends(...)
):
    todo = await use_case.execute(...)
    return TodoResponse.from_entity(todo)
```

**Note**: Router is THIN - just calls use case, converts response. No business logic.

#### `api/v1/routers/leave.py`, `holiday.py`, `auth.py`
**Purpose**: Routes for other endpoints.

**Same pattern**: Thin controllers delegating to use cases.

#### `api/v1/routers/calendar.py`
**Purpose**: Routes for calendar aggregation.

**Responsibility**:
- Provide monthly, weekly, daily calendar views
- Call calendar use cases
- Convert entities to responses

**Why it exists**: Calendar is a cross-cutting concern spanning multiple aggregates.

#### `main.py`
**Purpose**: FastAPI application entry point.

**Responsibility**:
- Create FastAPI app
- Configure middleware (CORS)
- Register routers
- Handle startup/shutdown (database initialization)

**Why it exists**: Application bootstrap, composition root.

---

## Dependency Flow

### The Dependency Rule (Clean Architecture)

**Rule**: Dependencies only point INWARD, never outward.

```
Presentation → Application → Domain ← Infrastructure
```

**What this means**:
1. **Domain Layer** - No dependencies, pure business logic
2. **Application Layer** - Depends on Domain interfaces only
3. **Infrastructure Layer** - Depends on Domain (implements interfaces)
4. **Presentation Layer** - Depends on Application (uses use cases)

### Example Flow: Creating a Todo

1. **User sends HTTP POST** → `POST /api/v1/todos`

2. **Presentation Layer** (`todo.py router`)
   - Receives request
   - Validates with Pydantic schema (`TodoCreate`)
   - Extracts current user from JWT

3. **Calls Application Layer** (`CreateTodoUseCase`)
   - Router: `use_case.execute(...)`

4. **Application Layer orchestrates**:
   - Creates domain entity: `todo = Todo(...)`
   - Calls repository: `await repository.save(todo)`

5. **Infrastructure Layer** (`SQLAlchemyTodoRepository`)
   - Converts domain entity to DB model
   - Saves to database
   - Converts back to domain entity
   - Returns to application layer

6. **Back to Presentation**:
   - Application returns domain entity
   - Router converts to `TodoResponse`
   - FastAPI serializes to JSON
   - Returns HTTP 201 Created

**Key Points**:
- Business logic in `Todo` entity (domain)
- Orchestration in `CreateTodoUseCase` (application)
- Database details in `SQLAlchemyTodoRepository` (infrastructure)
- HTTP details in router (presentation)
- Each layer has ONE responsibility

### Dependency Injection Flow

```
main.py
  ├─ Registers routers
  │
  └─ Routers use dependencies.py
      │
      ├─ get_db() → AsyncSession
      │
      ├─ get_todo_repository(db) → SQLAlchemyTodoRepository
      │
      ├─ get_create_todo_use_case(repo) → CreateTodoUseCase
      │
      └─ get_current_user(token, user_repo) → User

Router function receives:
  - current_user: User (from JWT)
  - use_case: CreateTodoUseCase (with injected repository)
```

**Benefits**:
- Testable (inject mocks)
- Flexible (swap implementations)
- Clean (no manual object construction)

---

## Benefits of This Architecture

### 1. Separation of Concerns
Each layer has a single, well-defined responsibility. Changes in one layer don't cascade to others.

### 2. Testability
- Domain layer testable without database or web framework
- Use cases testable with mock repositories
- Repositories testable with in-memory database

### 3. Maintainability
- Business logic centralized in entities
- Easy to find where to make changes
- Clear file organization

### 4. Flexibility
- Swap database (PostgreSQL → MongoDB) by changing infrastructure only
- Swap web framework (FastAPI → Flask) by changing presentation only
- Business logic remains unchanged

### 5. Domain Focus
- Code reads like business language
- Non-technical stakeholders can understand domain layer
- Ubiquitous language enforced in code

### 6. Scalability
- Can scale horizontally (stateless use cases)
- Can separate bounded contexts into microservices
- Clear boundaries make this possible

### 7. Onboarding
- New developers can understand one layer at a time
- Clear patterns reduce cognitive load
- Self-documenting architecture

---

## Common DDD Patterns Applied

### 1. Repository Pattern
**Problem**: Domain shouldn't know about database.

**Solution**: Domain defines interface, infrastructure implements.

```python
# Domain
class TodoRepository(ABC):
    async def save(self, todo: Todo) -> Todo: ...

# Infrastructure
class SQLAlchemyTodoRepository(TodoRepository):
    # Actual implementation with SQLAlchemy
```

### 2. Dependency Inversion
**Problem**: High-level modules shouldn't depend on low-level modules.

**Solution**: Both depend on abstractions (interfaces).

```
Application (high-level) → TodoRepository (interface) ← Infrastructure (low-level)
```

### 3. Ubiquitous Language
**Problem**: Developers and business speak different languages.

**Solution**: Use business terms in code.

```python
# Bad: record.update_flag(3)
# Good: todo.complete()

# Bad: leave.status = 2
# Good: leave.approve(approver_id)
```

### 4. Aggregate Pattern
**Problem**: Managing consistency across related objects.

**Solution**: Group objects into aggregates with a root.

```python
class Leave:  # Aggregate root
    date_range: DateRange  # Value object inside aggregate
    
    def approve(self, approver_id):
        # Aggregate root enforces rules across aggregate
```

### 5. Factory Pattern (Implicit)
**Problem**: Complex object construction.

**Solution**: Entities validate in `__post_init__`.

```python
@dataclass
class Todo:
    def __post_init__(self):
        if not self.title:
            raise ValueError("Title required")
```

---

## Summary

This Calendar Application is built with **strict DDD principles**:

1. **Pure Domain Layer** - No framework dependencies, pure business logic
2. **Clear Boundaries** - Each layer has one responsibility
3. **Dependency Inversion** - Domain defines interfaces, infrastructure implements
4. **Aggregate Roots** - Entities control their own state
5. **Use Cases** - Application layer orchestrates, doesn't contain logic
6. **Repository Pattern** - Abstract data access
7. **Ubiquitous Language** - Business terms in code

The result is a **maintainable, testable, scalable** application where business logic is front and center, not buried in framework code.

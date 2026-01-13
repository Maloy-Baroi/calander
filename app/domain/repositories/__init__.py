"""
Repository interfaces (abstract base classes).
These define the contract for data access without implementation details.
Following DDD: Repositories are defined in the domain, implemented in infrastructure.
"""
from abc import ABC, abstractmethod
from typing import Generic, Optional, TypeVar, List
from uuid import UUID
from datetime import date

from app.domain.entities import Todo, Leave, Holiday, User
from app.domain.value_objects import LeaveStatus, TodoStatus


T = TypeVar("T")


class Repository(ABC, Generic[T]):
    """Base repository interface defining common operations."""
    
    @abstractmethod
    async def save(self, entity: T) -> T:
        """Save an entity (create or update)."""
        pass
    
    @abstractmethod
    async def get_by_id(self, entity_id: UUID) -> Optional[T]:
        """Retrieve an entity by its ID."""
        pass
    
    @abstractmethod
    async def delete(self, entity_id: UUID) -> bool:
        """Delete an entity by its ID."""
        pass
    
    @abstractmethod
    async def list_all(self) -> List[T]:
        """List all entities."""
        pass


class TodoRepository(Repository[Todo]):
    """Repository interface for Todo aggregate."""
    
    @abstractmethod
    async def find_by_user_id(
        self,
        user_id: UUID,
        status: Optional[TodoStatus] = None
    ) -> List[Todo]:
        """Find todos for a specific user, optionally filtered by status."""
        pass
    
    @abstractmethod
    async def find_by_due_date_range(
        self,
        user_id: UUID,
        start_date: date,
        end_date: date
    ) -> List[Todo]:
        """Find todos due within a date range for a user."""
        pass


class LeaveRepository(Repository[Leave]):
    """Repository interface for Leave aggregate."""
    
    @abstractmethod
    async def find_by_user_id(
        self,
        user_id: UUID,
        status: Optional[LeaveStatus] = None
    ) -> List[Leave]:
        """Find leaves for a specific user, optionally filtered by status."""
        pass
    
    @abstractmethod
    async def find_overlapping_leaves(
        self,
        user_id: UUID,
        start_date: date,
        end_date: date,
        exclude_id: Optional[UUID] = None
    ) -> List[Leave]:
        """
        Find leaves that overlap with the given date range.
        Used to prevent overlapping leave requests.
        """
        pass
    
    @abstractmethod
    async def find_by_date_range(
        self,
        user_id: UUID,
        start_date: date,
        end_date: date
    ) -> List[Leave]:
        """Find leaves within a date range for a user."""
        pass


class HolidayRepository(Repository[Holiday]):
    """Repository interface for Holiday entity."""
    
    @abstractmethod
    async def find_by_year(self, year: int) -> List[Holiday]:
        """Find all holidays in a specific year."""
        pass
    
    @abstractmethod
    async def find_by_month(self, year: int, month: int) -> List[Holiday]:
        """Find all holidays in a specific month."""
        pass
    
    @abstractmethod
    async def find_by_date_range(
        self,
        start_date: date,
        end_date: date
    ) -> List[Holiday]:
        """Find holidays within a date range."""
        pass


class UserRepository(Repository[User]):
    """Repository interface for User entity."""
    
    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[User]:
        """Find a user by their email address."""
        pass
    
    @abstractmethod
    async def email_exists(self, email: str) -> bool:
        """Check if an email is already registered."""
        pass

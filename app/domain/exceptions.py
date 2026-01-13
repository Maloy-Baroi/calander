"""
Domain-specific exceptions.
These represent business rule violations and domain errors.
"""


class DomainException(Exception):
    """Base exception for all domain errors."""
    pass


class EntityNotFoundError(DomainException):
    """Raised when an entity cannot be found."""
    pass


class InvalidOperationError(DomainException):
    """Raised when an operation violates business rules."""
    pass


class OverlappingLeaveError(DomainException):
    """Raised when leave dates overlap with existing leave."""
    pass


class InvalidDateRangeError(DomainException):
    """Raised when date range is invalid."""
    pass


class UnauthorizedOperationError(DomainException):
    """Raised when user attempts unauthorized operation."""
    pass


class InvalidStatusTransitionError(DomainException):
    """Raised when status transition is not allowed."""
    pass

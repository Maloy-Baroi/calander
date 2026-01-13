"""
User Entity
Represents a user in the system (part of User bounded context).
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class User:
    """
    User Entity.
    
    Represents a user who can create todos and request leaves.
    This is a simplified user model focused on calendar domain needs.
    """
    email: str
    hashed_password: str
    id: UUID = field(default_factory=uuid4)
    full_name: Optional[str] = None
    is_active: bool = True
    is_admin: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    def __post_init__(self):
        """Validate the user after initialization."""
        if not self.email or "@" not in self.email:
            raise ValueError("Valid email is required")
        
        if not self.hashed_password:
            raise ValueError("Password is required")
    
    def deactivate(self) -> None:
        """Deactivate the user account."""
        self.is_active = False
        self.updated_at = datetime.utcnow()
    
    def activate(self) -> None:
        """Activate the user account."""
        self.is_active = True
        self.updated_at = datetime.utcnow()
    
    def update_profile(self, full_name: Optional[str] = None) -> None:
        """Update user profile information."""
        if full_name is not None:
            self.full_name = full_name
        
        self.updated_at = datetime.utcnow()
    
    def can_approve_leaves(self) -> bool:
        """Check if user has permission to approve leaves."""
        return self.is_admin

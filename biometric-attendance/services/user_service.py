from dataclasses import dataclass
from typing import Optional, Dict


@dataclass
class User:
    """User data model."""
    user_id: str
    name: str
    role: str
    active: bool


def get_user_by_id(user_id: str) -> Optional[User]:
    """
    Retrieve user by ID from stubbed in-memory data.
    
    Args:
        user_id: User identifier
    
    Returns:
        User object if found, None otherwise
    """
    if not user_id or not isinstance(user_id, str):
        return None
    
    stub_users: Dict[str, User] = {
        "admin_001": User("admin_001", "System Administrator", "ADMIN", True),
        "user_001": User("user_001", "John Doe", "USER", True),
        "user_002": User("user_002", "Jane Smith", "USER", False),
        "user_003": User("user_003", "Bob Johnson", "USER", True)
    }
    
    return stub_users.get(user_id)


def is_user_active(user: User) -> bool:
    """
    Check if user is active and valid.
    
    Args:
        user: User object to check
    
    Returns:
        True if user is active, False otherwise
    """
    if not isinstance(user, User):
        return False
    
    if not user.user_id or not isinstance(user.user_id, str):
        return False
    
    if not user.role or user.role not in ["USER", "ADMIN"]:
        return False
    
    return user.active


def validate_user_access(user_id: str) -> None:
    """
    Validate user access by checking existence and active status.
    
    Args:
        user_id: User identifier to validate
    
    Raises:
        ValueError: If user does not exist or is inactive
    """
    if not user_id or not isinstance(user_id, str):
        raise ValueError("Invalid user ID: must be non-empty string")
    
    user = get_user_by_id(user_id)
    
    if user is None:
        raise ValueError(f"User not found: {user_id}")
    
    if not is_user_active(user):
        raise ValueError(f"User is inactive: {user_id}")


def get_all_users() -> list[User]:
    """
    Get all users from stubbed data.
    
    Returns:
        List of all users
    """
    return [
        User("admin_001", "System Administrator", "ADMIN", True),
        User("user_001", "John Doe", "USER", True),
        User("user_002", "Jane Smith", "USER", False),
        User("user_003", "Bob Johnson", "USER", True)
    ]


def get_users_by_role(role: str) -> list[User]:
    """
    Get users filtered by role.
    
    Args:
        role: Role to filter by ("USER" or "ADMIN")
    
    Returns:
        List of users with specified role
    
    Raises:
        ValueError: If role is invalid
    """
    if not role or role not in ["USER", "ADMIN"]:
        raise ValueError("Invalid role: must be 'USER' or 'ADMIN'")
    
    all_users = get_all_users()
    return [user for user in all_users if user.role == role]


def get_active_users() -> list[User]:
    """
    Get all active users.
    
    Returns:
        List of active users
    """
    all_users = get_all_users()
    return [user for user in all_users if user.active]


def update_user_status(user_id: str, active: bool) -> User:
    """
    Update user active status.
    
    Args:
        user_id: User identifier
        active: New active status
    
    Returns:
        Updated user object
    
    Raises:
        ValueError: If user does not exist
    """
    user = get_user_by_id(user_id)
    
    if user is None:
        raise ValueError(f"User not found: {user_id}")
    
    updated_user = User(
        user_id=user.user_id,
        name=user.name,
        role=user.role,
        active=active
    )
    
    return updated_user


def validate_user_role(user: User, required_role: str) -> None:
    """
    Validate user has required role.
    
    Args:
        user: User object to validate
        required_role: Required role ("USER" or "ADMIN")
    
    Raises:
        ValueError: If user does not have required role
    """
    if not isinstance(user, User):
        raise ValueError("Invalid user object")
    
    if not required_role or required_role not in ["USER", "ADMIN"]:
        raise ValueError("Invalid required role: must be 'USER' or 'ADMIN'")
    
    if user.role != required_role:
        raise ValueError(
            f"User {user.user_id} has role '{user.role}' but required role is '{required_role}'"
        )

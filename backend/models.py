from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime

CategoryEnum = Literal["Billing", "Refund", "Account Access", "Cancellation", "General Inquiry"]


class TraceCreate(BaseModel):
    user_message: str
    bot_response: str
    response_time_ms: int
    timestamp: Optional[str] = None


class Trace(BaseModel):
    id: str
    user_message: str
    bot_response: str
    category: CategoryEnum
    timestamp: str
    response_time_ms: int


class CategoryStat(BaseModel):
    category: str
    count: int
    percentage: float


class Analytics(BaseModel):
    total_traces: int
    category_breakdown: list[CategoryStat]
    avg_response_time_ms: float


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    response_time_ms: int



class User:
    """
    Represents an application user.

    Fields
    ------
    id          : int           Auto-incremented primary key
    name        : str           Display name
    email       : str           Unique email address (validated)
    password    : str           Salted SHA-256 hash  (never stored in plain text)
    is_active   : bool          Soft-delete / ban flag
    is_admin    : bool          Superuser flag
    created_at  : datetime      UTC timestamp of registration
    """

    _store: list["User"] = []
    _next_id: int = 1

    EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, *, name: str, email: str, password: str,
                 is_active: bool = True, is_admin: bool = False):
        self.id = User._next_id
        User._next_id += 1
        self.name = name
        self.email = email.lower().strip()
        self.password = self._hash(password)
        self.is_active = is_active
        self.is_admin = is_admin
        self.created_at = datetime.utcnow().isoformat() + "Z"

    # ── password helpers ────────────────────────────────────────────────────

    @staticmethod
    def _hash(plain: str) -> str:
        """Return 'salt$hash' using a random 16-byte salt + SHA-256."""
        salt = os.urandom(16).hex()
        digest = hashlib.sha256(f"{salt}{plain}".encode()).hexdigest()
        return f"{salt}${digest}"

    def check_password(self, plain: str) -> bool:
        salt, digest = self.password.split("$")
        attempt = hashlib.sha256(f"{salt}{plain}".encode()).hexdigest()
        return attempt == digest

    def set_password(self, plain: str) -> None:
        self.password = self._hash(plain)

    # ── serialisation ───────────────────────────────────────────────────────

    def to_dict(self) -> dict:
        """Safe public representation — password hash excluded."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "is_active": self.is_active,
            "is_admin": self.is_admin,
            "created_at": self.created_at,
        }

    # ── class-level store operations ────────────────────────────────────────

    @classmethod
    def create(cls, *, name: str, email: str, password: str) -> "User":
        email = email.lower().strip()
        if not cls.EMAIL_RE.match(email):
            raise ValueError("Invalid email address")
        if cls.find_by_email(email):
            raise ValueError("Email already registered")
        user = cls(name=name, email=email, password=password)
        cls._store.append(user)
        return user

    @classmethod
    def all(cls) -> list["User"]:
        return list(cls._store)

    @classmethod
    def find_by_id(cls, user_id: int) -> "User | None":
        return next((u for u in cls._store if u.id == user_id), None)

    @classmethod
    def find_by_email(cls, email: str) -> "User | None":
        return next((u for u in cls._store if u.email == email.lower().strip()), None)

    @classmethod
    def delete(cls, user_id: int) -> bool:
        before = len(cls._store)
        cls._store = [u for u in cls._store if u.id != user_id]
        return len(cls._store) < before

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email!r}>"

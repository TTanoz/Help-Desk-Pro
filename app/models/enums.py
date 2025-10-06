from enum import Enum


class Status(str, Enum):
    open = "open"
    in_progress = "in_progress"
    resolved = "resolved"
    closed = "closed"


class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"

class Roles(str, Enum):
    admin = "admin"
    agent = "agent"
    customer = "customer"

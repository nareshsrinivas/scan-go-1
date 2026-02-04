"""Routes module initialization"""
from .item_routes import router as item_router
from .payment_routes import router as payment_router
from .exit_routes import router as exit_router
from .health_routes import router as health_router

__all__ = [
    "item_router",
    "payment_router",
    "exit_router",
    "health_router"
]
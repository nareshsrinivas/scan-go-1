"""
Scan & Pay System - FastAPI Main Application

This is the main entry point for the FastAPI backend server.

Complete API Endpoints:
1. POST /api/items/scan - Scan product QR code
2. POST /api/payments/create - Create payment intent
3. POST /api/payments/callback - Receive UPI payment callback
4. POST /api/exit/internal/generate-token - Save exit token (from n8n)
5. POST /api/exit/verify - Verify exit at gate
6. GET /health - Health check
7. POST /api/items/create - Create new item (admin)

Architecture:
- Frontend: React (scans QR, shows payment UI, displays exit QR)
- Backend: FastAPI (this file - handles all business logic)
- Database: PostgreSQL (stores items, payments, tokens, audit logs)
- Automation: n8n (generates tokens, fraud checks, AI orchestration)
- AI Service: Optional (visual verification at exit)

Data Flow:
1. Customer scans item QR → Frontend → Backend (scan API)
2. Customer pays → Frontend → Backend (create payment API)
3. UPI gateway → Backend (callback API) → n8n trigger
4. n8n generates token → Backend (generate token API)
5. Frontend shows exit QR
6. Gate scans → Backend (verify API) → n8n + AI → Allow/Block
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from database import Base, engine
from routes import item_router, payment_router, exit_router, health_router
from core import settings, logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager
    Handles startup and shutdown events
    """
    # Startup
    logger.info("Starting Scan & Pay System...")
    logger.info(f"Creating database tables...")
    
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {str(e)}")
    
    logger.info("System ready!")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Scan & Pay System...")
    await engine.dispose()
    logger.info("System shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    Scan & Pay System - Self-Checkout Solution
    
    ## Features
    * QR-based product scanning
    * UPI payment integration
    * Secure exit token generation
    * Automated exit verification
    * Optional AI visual verification
    * Fraud prevention via n8n automation
    
    ## API Flow
    1. Scan Item → Create Payment → Payment Callback
    2. n8n generates exit token
    3. Verify Exit → Allow/Block decision
    """,
    lifespan=lifespan,
    debug=settings.DEBUG
)

# Configure CORS - Allow all origins in development
# Note: When allow_origins is ["*"], allow_credentials MUST be False
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=False,  # Must be False when using wildcard origin
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Include routers
app.include_router(health_router)
app.include_router(item_router)
app.include_router(payment_router)
app.include_router(exit_router)


@app.get("/")
async def root():
    """Root endpoint with system information"""
    return {
        "message": "Scan & Pay System API",
        "version": settings.APP_VERSION,
        "status": "operational",
        "docs": "/docs",
        "health": "/health",
        "endpoints": {
            "items": "/api/items/scan",
            "payments": "/api/payments/create",
            "exit": "/api/exit/verify"
        }
    }


@app.get("/api")
async def api_info():
    """API information and available endpoints"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "total_apis": 7,
        "apis": [
            {
                "number": 1,
                "name": "Scan Item",
                "method": "POST",
                "endpoint": "/api/items/scan",
                "purpose": "Scan product QR code and get details",
                "variables": {
                    "request": {"item_uuid": "string"},
                    "response": {
                        "item_uuid": "string",
                        "name": "string",
                        "price": "float",
                        "size": "string",
                        "status": "string"
                    }
                }
            },
            {
                "number": 2,
                "name": "Create Payment",
                "method": "POST",
                "endpoint": "/api/payments/create",
                "purpose": "Create payment intent and get UPI link",
                "variables": {
                    "request": {
                        "item_uuid": "string",
                        "customer_phone": "string (optional)",
                        "customer_email": "string (optional)",
                        "customer_name": "string (optional)"
                    },
                    "response": {
                        "payment_uuid": "string",
                        "amount": "float",
                        "upi_link": "string",
                        "status": "PENDING"
                    }
                }
            },
            {
                "number": 3,
                "name": "Payment Callback",
                "method": "POST",
                "endpoint": "/api/payments/callback",
                "purpose": "Receive payment status from UPI gateway",
                "variables": {
                    "request": {
                        "payment_uuid": "string",
                        "status": "SUCCESS | FAILED",
                        "upi_txn_id": "string"
                    },
                    "side_effects": [
                        "Updates payment status",
                        "Updates item status to SOLD",
                        "Triggers n8n automation"
                    ]
                }
            },
            {
                "number": 4,
                "name": "Generate Exit Token",
                "method": "POST",
                "endpoint": "/api/exit/internal/generate-token",
                "purpose": "Save exit token generated by n8n",
                "caller": "n8n (internal)",
                "variables": {
                    "request": {
                        "exit_token_uuid": "string",
                        "payment_uuid": "string",
                        "item_uuid": "string",
                        "raw_token": "string",
                        "token_hash": "string",
                        "expires_at": "datetime"
                    }
                }
            },
            {
                "number": 5,
                "name": "Verify Exit",
                "method": "POST",
                "endpoint": "/api/exit/verify",
                "purpose": "Verify customer exit at gate",
                "variables": {
                    "request": {
                        "exit_token": "string",
                        "gate_id": "string (optional)"
                    },
                    "response": {
                        "allow_exit": "boolean",
                        "message": "string",
                        "item_details": "object",
                        "ai_verified": "boolean"
                    }
                }
            },
            {
                "number": 6,
                "name": "Health Check",
                "method": "GET",
                "endpoint": "/health",
                "purpose": "Check system health"
            },
            {
                "number": 7,
                "name": "Create Item",
                "method": "POST",
                "endpoint": "/api/items/create",
                "purpose": "Add new product (admin)"
            }
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
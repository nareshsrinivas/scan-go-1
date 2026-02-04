# Scan & Pay System - Complete Self-Checkout Solution

# - core idea and logic 
This system enables in-store self-checkout by allowing customers to scan product QR codes, pay via UPI, receive a secure time-bound exit QR, and exit after automated verification using backend logic, n8n-based automation, and optional AI-based visual validation — eliminating checkout queues while maintaining security.

## 🚀 Project Overview

A revolutionary **in-store self-checkout system** that eliminates billing counter queues by allowing customers to scan products, pay via UPI, and exit through automated verification gates.

### Core Concept
> **"Customer scans QR code inside the store to make payment; verification happens only at exit – eliminating billing counter lines."**

---

## 📋 Table of Contents
1. [System Architecture](#system-architecture)
2. [Tech Stack](#tech-stack)
3. [Complete API Documentation](#complete-api-documentation)
4. [Database Schema](#database-schema)
5. [Installation & Setup](#installation--setup)
6. [Running the System](#running-the-system)
7. [Testing the Flow](#testing-the-flow)
8. [n8n Workflows](#n8n-workflows)
9. [AI Service (Optional)](#ai-service-optional)
10. [Security Features](#security-features)

---

## 🏗️ System Architecture

### Component Diagram
```
┌─────────────┐
│   Customer  │
│   (Mobile)  │
└──────┬──────┘
       │ Scans QR, Pays
       ↓
┌─────────────────────────────────────────┐
│         React Frontend (Port 5173)      │
│  - QR Scanner                           │
│  - Payment UI                           │
│  - Exit QR Display                      │
└──────┬──────────────────────────────────┘
       │ REST API
       ↓
┌─────────────────────────────────────────┐
│      FastAPI Backend (Port 8000)        │
│  - Item Validation                      │
│  - Payment Processing                   │
│  - Exit Token Management                │
│  - n8n Integration                      │
└──────┬────────┬─────────────────────────┘
       │        │
       ↓        ↓
┌──────────┐  ┌────────────────────┐
│PostgreSQL│  │  n8n (Port 5678)   │
│ Database │  │  - Token Generate  │
│          │  │  - Fraud Checks    │
│          │  │  - AI Orchestrate  │
└──────────┘  └─────────┬──────────┘
                        │
                        ↓
               ┌────────────────────┐
               │ AI Service (8001)  │
               │ - Image Match      │
               │ - OpenCV          │
               └────────────────────┘
```

### Complete Data Flow

#### Step 1-3: Product Scan & Validation
```
Customer → Frontend (Scan QR) → Backend (Validate Item) → Database → Backend → Frontend (Display Product)
```

#### Step 4-6: Payment Process
```
Frontend (Pay Button) → Backend (Create Payment) → UPI Gateway → Backend (Callback) → n8n Trigger
```

#### Step 7-8: Exit Token Generation
```
n8n (Generate Token + Expiry) → Backend (Save Token) → Frontend (Show Exit QR)
```

#### Step 9-11: Exit Verification
```
Gate Scanner → Backend (Verify Token) → n8n (Fraud Check) → AI (Optional) → Backend (Allow/Block) → Gate
```

---

## 💻 Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy (Async)
- **Security**: JWT, bcrypt, python-jose
- **HTTP Client**: httpx (for n8n/AI calls)

### Frontend
- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **QR Scanner**: qr-scanner
- **QR Generator**: qrcode.react
- **HTTP Client**: Axios
- **State Management**: React Query

### Automation
- **Platform**: n8n
- **Deployment**: Docker
- **Webhooks**: Payment success, Exit verification

### AI Service (Optional)
- **Framework**: FastAPI/Flask
- **Vision**: OpenCV
- **Image Processing**: Pillow

### Database
- **Engine**: PostgreSQL 15
- **Migration**: Alembic
- **Connection**: asyncpg

---

## 📡 Complete API Documentation

### API 1: Scan Item
**Endpoint**: `POST /api/items/scan`

**Purpose**: Scan product QR code and retrieve details

**Request**:
```json
{
  "item_uuid": "abc123xyz456"
}
```

**Response**:
```json
{
  "item_uuid": "abc123xyz456",
  "name": "Black T-Shirt",
  "price": 799.00,
  "size": "L",
  "status": "AVAILABLE",
  "store_uuid": "store001",
  "description": "Premium cotton T-shirt",
  "category": "Apparel",
  "image_url": "https://example.com/image.jpg",
  "barcode": "1234567890"
}
```

**Variables**:
- `item_uuid` (string): Unique identifier from QR code

**Frontend Usage**:
```typescript
const item = await scanItem(itemUuid);
```

---

### API 2: Create Payment
**Endpoint**: `POST /api/payments/create`

**Purpose**: Create payment intent and generate UPI link

**Request**:
```json
{
  "item_uuid": "abc123xyz456",
  "customer_phone": "+919876543210",
  "customer_email": "user@example.com",
  "customer_name": "John Doe"
}
```

**Response**:
```json
{
  "payment_uuid": "pay_xyz789",
  "item_uuid": "abc123xyz456",
  "amount": 799.00,
  "status": "PENDING",
  "upi_link": "upi://pay?pa=merchant@upi&pn=Store&tr=pay_xyz789&am=799&cu=INR",
  "created_at": "2024-02-03T10:30:00Z"
}
```

**Variables**:
- `item_uuid` (string): Item being purchased
- `customer_phone` (string, optional): Customer phone
- `customer_email` (string, optional): Customer email
- `customer_name` (string, optional): Customer name

**Side Effects**:
- Item status changes to RESERVED
- Payment record created with PENDING status

---

### API 3: Payment Callback
**Endpoint**: `POST /api/payments/callback`

**Purpose**: Receive payment status from UPI gateway

**Request**:
```json
{
  "payment_uuid": "pay_xyz789",
  "status": "SUCCESS",
  "upi_txn_id": "UPI123456789",
  "callback_signature": "signature_here"
}
```

**Response**:
```json
{
  "success": true,
  "message": "Payment callback processed",
  "payment_uuid": "pay_xyz789",
  "status": "SUCCESS"
}
```

**Variables**:
- `payment_uuid` (string): Payment identifier
- `status` (string): "SUCCESS" or "FAILED"
- `upi_txn_id` (string): UPI transaction ID

**Side Effects**:
- Updates payment status
- Updates item status to SOLD (if success)
- **Triggers n8n webhook** for token generation

---

### API 4: Generate Exit Token (Internal - n8n calls this)
**Endpoint**: `POST /api/exit/internal/generate-token`

**Purpose**: Save exit token generated by n8n

**Request**:
```json
{
  "exit_token_uuid": "exit_abc123",
  "payment_uuid": "pay_xyz789",
  "item_uuid": "abc123xyz456",
  "raw_token": "secure_token_for_qr_code_12345",
  "token_hash": "hashed_token_value_sha256",
  "expires_at": "2024-02-03T10:31:00Z"
}
```

**Response**:
```json
{
  "exit_token_uuid": "exit_abc123",
  "raw_token": "secure_token_for_qr_code_12345",
  "expires_at": "2024-02-03T10:31:00Z",
  "qr_data": "secure_token_for_qr_code_12345"
}
```

**Variables**:
- `exit_token_uuid` (string): Unique token identifier
- `payment_uuid` (string): Associated payment
- `item_uuid` (string): Associated item
- `raw_token` (string): Unencrypted token for QR
- `token_hash` (string): SHA256 hash for database
- `expires_at` (datetime): Expiration time (30-60 seconds)

**Caller**: n8n automation (after payment success)

---

### API 5: Verify Exit
**Endpoint**: `POST /api/exit/verify`

**Purpose**: Verify customer exit at gate

**Request**:
```json
{
  "exit_token": "secure_token_for_qr_code_12345",
  "gate_id": "gate_south_01"
}
```

**Response** (Success):
```json
{
  "success": true,
  "message": "Exit authorized. Thank you for shopping!",
  "allow_exit": true,
  "item_details": {
    "name": "Black T-Shirt",
    "price": 799.00
  },
  "payment_details": {
    "amount": 799.00,
    "upi_txn_id": "UPI123456789"
  },
  "verification_timestamp": "2024-02-03T10:30:45Z",
  "ai_verified": true,
  "ai_confidence": "98.4%"
}
```

**Response** (Blocked):
```json
{
  "success": false,
  "message": "Exit token has expired. Please contact staff.",
  "allow_exit": false,
  "verification_timestamp": "2024-02-03T10:32:00Z",
  "ai_verified": false
}
```

**Variables**:
- `exit_token` (string): Raw token from QR code
- `gate_id` (string, optional): Gate identifier

**Verification Checks**:
1. Token exists in database
2. Token not expired
3. Token not already used
4. Payment is SUCCESS
5. n8n fraud rules pass
6. AI verification pass (optional)

**Possible Outcomes**:
- ✅ **ALLOW**: All checks passed
- ❌ **BLOCK**: Token invalid/expired/used
- 🚨 **FRAUD_ALERT**: Token reuse detected

---

### API 6: Health Check
**Endpoint**: `GET /health`

**Purpose**: System health status

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2024-02-03T10:30:00Z",
  "version": "1.0.0",
  "components": {
    "backend": "healthy",
    "n8n": "healthy",
    "ai_service": "healthy"
  },
  "message": "System operational"
}
```

---

### API 7: Create Item (Admin)
**Endpoint**: `POST /api/items/create`

**Purpose**: Add new product to system

**Request**:
```json
{
  "name": "Blue Jeans",
  "price": 1299.00,
  "size": "32",
  "store_uuid": "store001",
  "description": "Classic fit denim jeans",
  "category": "Apparel",
  "image_url": "https://example.com/jeans.jpg",
  "barcode": "9876543210"
}
```

---

## 🗄️ Database Schema

### Table 1: `items`
```sql
CREATE TABLE items (
    item_uuid VARCHAR(64) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    price FLOAT NOT NULL,
    size VARCHAR(50),
    store_uuid VARCHAR(64) NOT NULL,
    status VARCHAR(20) DEFAULT 'AVAILABLE',  -- AVAILABLE, SOLD, RESERVED
    barcode VARCHAR(100) UNIQUE,
    description VARCHAR(500),
    category VARCHAR(100),
    image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);

CREATE INDEX idx_items_uuid ON items(item_uuid);
CREATE INDEX idx_items_status ON items(status);
CREATE INDEX idx_items_barcode ON items(barcode);
```

### Table 2: `payments`
```sql
CREATE TABLE payments (
    payment_uuid VARCHAR(64) PRIMARY KEY,
    item_uuid VARCHAR(64) REFERENCES items(item_uuid),
    amount FLOAT NOT NULL,
    status VARCHAR(20) DEFAULT 'PENDING',  -- PENDING, SUCCESS, FAILED
    payment_method VARCHAR(20) DEFAULT 'UPI',
    upi_txn_id VARCHAR(100) UNIQUE,
    customer_phone VARCHAR(20),
    customer_email VARCHAR(255),
    customer_name VARCHAR(255),
    upi_link VARCHAR(500),
    callback_received_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);

CREATE INDEX idx_payments_uuid ON payments(payment_uuid);
CREATE INDEX idx_payments_item ON payments(item_uuid);
CREATE INDEX idx_payments_status ON payments(status);
```

### Table 3: `exit_tokens`
```sql
CREATE TABLE exit_tokens (
    exit_token_uuid VARCHAR(64) PRIMARY KEY,
    payment_uuid VARCHAR(64) REFERENCES payments(payment_uuid),
    item_uuid VARCHAR(64) REFERENCES items(item_uuid),
    token_hash VARCHAR(256) UNIQUE NOT NULL,
    raw_token VARCHAR(128) NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    used BOOLEAN DEFAULT FALSE,
    used_at TIMESTAMP,
    verified_by_ai BOOLEAN DEFAULT FALSE,
    ai_confidence_score VARCHAR(10),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_exit_tokens_hash ON exit_tokens(token_hash);
CREATE INDEX idx_exit_tokens_payment ON exit_tokens(payment_uuid);
```

### Table 4: `audit_logs`
```sql
CREATE TABLE audit_logs (
    log_uuid VARCHAR(64) PRIMARY KEY,
    event_type VARCHAR(100) NOT NULL,  -- ITEM_SCANNED, PAYMENT_CREATED, EXIT_VERIFICATION
    reference_uuid VARCHAR(64),
    user_identifier VARCHAR(255),
    ip_address VARCHAR(50),
    payload JSON,
    status VARCHAR(50),
    error_message VARCHAR(500),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_audit_event_type ON audit_logs(event_type);
CREATE INDEX idx_audit_ref_uuid ON audit_logs(reference_uuid);
```

---

## 🚀 Installation & Setup

### Prerequisites
```bash
- Python 3.10+
- Node.js 18+
- PostgreSQL 15
- Docker & Docker Compose (for n8n)
- Git
```

### Step 1: Clone Repository
```bash
git clone <repository-url>
cd scan_pay_system
```

### Step 2: Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp ../.env.example .env

# Edit .env with your database credentials
nano .env

# Run database migrations (create tables)
# Tables will auto-create on first run, or use Alembic:
alembic init alembic
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```

### Step 3: Frontend Setup
```bash
cd ../frontend

# Install dependencies
npm install

# Create environment file
echo "VITE_API_BASE_URL=http://localhost:8000" > .env
```

### Step 4: Database Setup
```bash
# Create PostgreSQL database
createdb scanpay_db

# Create user
psql -c "CREATE USER scanpay_user WITH PASSWORD 'scanpay_pass';"
psql -c "GRANT ALL PRIVILEGES ON DATABASE scanpay_db TO scanpay_user;"
```

### Step 5: n8n Setup
```bash
# Using Docker
docker run -d \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  n8nio/n8n
```

---

## ▶️ Running the System

### Terminal 1: Backend
```bash
cd backend
source venv/bin/activate
python main.py

# Or using uvicorn directly:
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Backend will be available at**: `http://localhost:8000`
**API Documentation**: `http://localhost:8000/docs`

### Terminal 2: Frontend
```bash
cd frontend
npm run dev
```

**Frontend will be available at**: `http://localhost:5173`

### Terminal 3: n8n
```bash
docker start n8n
```

**n8n will be available at**: `http://localhost:5678`

---

## 🧪 Testing the Flow

### 1. Create Test Item
```bash
curl -X POST http://localhost:8000/api/items/create \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test T-Shirt",
    "price": 499.00,
    "size": "M",
    "store_uuid": "store001",
    "category": "Apparel"
  }'

# Note the returned item_uuid
```

### 2. Test Full Flow
```bash
# Step 1: Scan Item
curl -X POST http://localhost:8000/api/items/scan \
  -H "Content-Type: application/json" \
  -d '{"item_uuid": "<YOUR_ITEM_UUID>"}'

# Step 2: Create Payment
curl -X POST http://localhost:8000/api/payments/create \
  -H "Content-Type: application/json" \
  -d '{
    "item_uuid": "<YOUR_ITEM_UUID>",
    "customer_phone": "+919876543210"
  }'

# Note the payment_uuid

# Step 3: Simulate Payment Success
curl -X POST http://localhost:8000/api/payments/callback \
  -H "Content-Type: application/json" \
  -d '{
    "payment_uuid": "<YOUR_PAYMENT_UUID>",
    "status": "SUCCESS",
    "upi_txn_id": "TEST123456"
  }'

# This will trigger n8n (if configured)
```

### 3. Test via Frontend
1. Open `http://localhost:5173`
2. Click "Start Scanning" or manually enter item UUID
3. Click "Pay Now"
4. Simulate payment success
5. View Exit QR code
6. Test exit verification

---

## 🤖 n8n Workflows

### Workflow 1: Payment Success Handler
**Webhook**: `POST http://localhost:5678/webhook/payment-success`

**Flow**:
```
Webhook Trigger
↓
Generate Secure Token (Function Node)
↓
Set Expiry (60 seconds from now)
↓
Encrypt Token (SHA256)
↓
HTTP Request to Backend
POST /api/exit/internal/generate-token
```

**Function Node Code**:
```javascript
// Generate secure token
const crypto = require('crypto');
const token = crypto.randomBytes(24).toString('base64url');
const tokenHash = crypto.createHash('sha256').update(token).digest('hex');

const exitTokenUuid = crypto.randomBytes(16).toString('hex');
const expiresAt = new Date(Date.now() + 60 * 1000).toISOString();

return {
  json: {
    exit_token_uuid: exitTokenUuid,
    payment_uuid: $json.payment_uuid,
    item_uuid: $json.item_uuid,
    raw_token: token,
    token_hash: tokenHash,
    expires_at: expiresAt
  }
};
```

### Workflow 2: Exit Verification Handler
**Webhook**: `POST http://localhost:5678/webhook/exit-verification`

**Flow**:
```
Webhook Trigger
↓
Fraud Check Rules
├─ Check velocity (how many exits in last 5 min)
├─ Check store location
├─ Check time of day
↓
AI Verification Trigger (if enabled)
↓
Decision Node
├─ ALLOW
└─ BLOCK
```

---

## 🤖 AI Service (Optional)

### Setup
```bash
cd ai_service

# Create requirements.txt
cat > requirements.txt << EOF
fastapi==0.109.0
uvicorn==0.27.0
opencv-python==4.8.1
pillow==10.1.0
numpy==1.26.2
EOF

pip install -r requirements.txt
```

### Create AI Service
```python
# ai_service/app.py
from fastapi import FastAPI
import cv2
import numpy as np

app = FastAPI()

@app.post("/verify")
async def verify_item(request: dict):
    """
    AI-based visual verification
    
    Compares:
    - Item reference image from database
    - Exit camera capture
    
    Returns match confidence
    """
    item_uuid = request.get("item_uuid")
    exit_camera_data = request.get("exit_camera_data")
    
    # Mock implementation
    # In production: actual computer vision matching
    confidence = 98.4
    match = confidence > 90
    
    return {
        "match": match,
        "confidence": f"{confidence}%",
        "item_uuid": item_uuid,
        "method": "OpenCV_ORB_Matching"
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
```

### Run AI Service
```bash
python app.py
```

---

## 🔒 Security Features

### 1. UUID-Based Identification
- All entities use secure UUIDs
- No sequential IDs (prevents enumeration attacks)

### 2. Exit Token Security
- **Time-limited**: 30-60 second expiry
- **Single-use**: Marked as used after verification
- **Encrypted**: SHA256 hash stored in database
- **Secure generation**: Using cryptographically secure random

### 3. Payment Verification
- Callback signature validation
- Idempotent processing (prevents double-processing)
- Status state machine (prevents invalid transitions)

### 4. Fraud Prevention (via n8n)
- Token reuse detection
- Velocity checks (multiple exits in short time)
- Time-of-day analysis
- Store location validation

### 5. AI Verification (Optional but Impactful)
- Visual item matching
- Confidence threshold
- Fail-safe design (system works even if AI fails)

---

## 📊 System Variables Summary

### Backend Core Variables
```python
# Item
item_uuid: str           # UUID v4, 64 chars
name: str               # Product name
price: float            # Price in INR
status: ItemStatus      # AVAILABLE, SOLD, RESERVED
store_uuid: str         # Store identifier

# Payment
payment_uuid: str       # UUID v4, 64 chars
item_uuid: str          # Foreign key to items
amount: float           # Payment amount
status: PaymentStatus   # PENDING, SUCCESS, FAILED
upi_txn_id: str        # UPI transaction ID
upi_link: str          # UPI deep link

# Exit Token
exit_token_uuid: str    # UUID v4, 64 chars
payment_uuid: str       # Foreign key to payments
token_hash: str         # SHA256 hash
raw_token: str          # Unencrypted token for QR
expires_at: datetime    # Expiration timestamp
used: bool              # Usage flag
```

### API Request/Response Variables
See [Complete API Documentation](#complete-api-documentation) section above.

---

## 🎯 Production Deployment Checklist

- [ ] Change `SECRET_KEY` in `.env` (use `openssl rand -hex 32`)
- [ ] Set `DEBUG=False` in production
- [ ] Use proper PostgreSQL credentials
- [ ] Enable HTTPS/SSL for all services
- [ ] Configure n8n with authentication
- [ ] Set up proper UPI gateway integration
- [ ] Enable AI service with production model
- [ ] Configure CORS for production domains
- [ ] Set up monitoring and logging
- [ ] Configure database backups
- [ ] Set up rate limiting
- [ ] Configure firewall rules
- [ ] Enable audit logging
- [ ] Set up alerting for fraud detection
- [ ] Configure proper exit token expiry

---

## 📞 Support & Documentation

- **Backend API Docs**: `http://localhost:8000/docs`
- **API Info Endpoint**: `http://localhost:8000/api`
- **Health Check**: `http://localhost:8000/health`

---

## 🏆 Key Features

✅ **No Billing Counter Queues**
✅ **QR-Based Self-Checkout**
✅ **UPI Payment Integration**
✅ **Secure Exit Verification**
✅ **Automated Fraud Detection**
✅ **Optional AI Visual Verification**
✅ **Real-time Exit Token Generation**
✅ **Complete Audit Trail**
✅ **Scalable Architecture**
✅ **Production-Ready Code**

---

## 🎓 System Summary (For Interviews/Presentations)

**"This system enables in-store self-checkout by allowing customers to scan product QR codes, pay via UPI, receive a secure time-bound exit QR, and exit after automated verification using backend logic, n8n-based automation, and optional AI-based visual validation — eliminating checkout queues while maintaining security."**

**Tech Stack**: React + FastAPI + PostgreSQL + n8n + OpenCV
**Total APIs**: 7 core endpoints
**Security**: UUID-based, token encryption, fraud detection, AI verification
**Scalability**: Async operations, microservices-ready architecture

---

**Built with ❤️ for modern retail experiences**
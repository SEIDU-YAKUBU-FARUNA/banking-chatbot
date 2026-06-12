# main.py
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
import database
import chatbot

app = FastAPI(
    title="ABC Bank Security & Access Control API",
    description="Backend services featuring role-based data isolation and analytics routing.",
    version="3.0.0"
)

@app.on_event("startup")
def startup_event():
    database.init_db()
    database.seed_initial_data()


class RegisterRequest(BaseModel):
    username: str
    password: str

# Data Transfer Validation Models
class LoginRequest(BaseModel):
    username: str
    password: str

class ChatRequest(BaseModel):
    message: str

class ReportRequest(BaseModel):
    media_type: str       
    sender_identity: str  
    message_content: str

class VerifyRequest(BaseModel):
    identity_to_check: str



# =====================================================================
# SECURITY & AUTHENTICATION ENDPOINTS
# =====================================================================

@app.post("/api/register")
def register(payload: RegisterRequest):
    """
    API endpoint to handle new user self-registration.
    """
    if not payload.username.strip() or not payload.password.strip():
        raise HTTPException(status_code=400, detail="Username and password cannot be empty.")
        
    # Call our database function
    is_created = database.register_user(payload.username, payload.password)
    
    if not is_created:
        raise HTTPException(status_code=400, detail="Username is already taken. Try another one.")
        
    return {"status": "success", "message": "Account created successfully! Proceed to Login."}

@app.post("/api/login")
def login(payload: LoginRequest):
    """
    Authenticates a user profile session and determines dashboard visibility authorization.
    """
    user = database.get_user(payload.username)
    
    if not user or user["password"] != payload.password:
        raise HTTPException(status_code=401, detail="Invalid account username or security password")
        
    return {
        "status": "authenticated",
        "username": user["username"],
        "role": user["role"] # Crucial: Let the frontend know if this is a 'user' or 'admin'
    }


# =====================================================================
# ADMIN DASHBOARD SECURE PIPELINE (Role Guarded)
# =====================================================================

@app.get("/api/admin/metrics")
def get_dashboard_analytics(role: str):
    """
    Secure metric route. Returns analytics data if role parameter matches 'admin'.
    Throws a 403 Forbidden exception if standard user accounts attempt access.
    """
    if role != "admin":
        raise HTTPException(
            status_code=403, 
            detail="Access Denied: Your account profile lacks sufficient privilege scopes to view the metrics dashboard."
        )
        
    metrics = database.get_admin_dashboard_metrics()
    return metrics


# =====================================================================
# STANDARD APPLICATION SERVICE ENDPOINTS
# =====================================================================
@app.get("/")
def read_root():
    return {"status": "online", "system": "Role-Isolated Security Gateway"}

@app.post("/api/chat")
def general_chat(payload: ChatRequest):
    user_msg = payload.message.strip()
    if not user_msg:
        raise HTTPException(status_code=400, detail="Message content cannot be empty")
    bot_reply = chatbot.process_message(user_msg)
    return {"reply": bot_reply}

@app.post("/api/report")
def submit_scam_report(payload: ReportRequest):
    m_type = payload.media_type.strip().lower()
    identity = payload.sender_identity.strip().lower()
    content = payload.message_content.strip()
    
    if not m_type or not identity or not content:
        raise HTTPException(status_code=400, detail="All reporting fields are required")
        
    score, risk_level = chatbot.calculate_scam_risk(content)
    database.save_scam_report(m_type, identity, content, score, risk_level)
    
    return {
        "status": "success",
        "analysis": {"risk_score": score, "risk_level": risk_level}
    }

@app.post("/api/verify")
def cross_check_media(payload: VerifyRequest):
    target = payload.identity_to_check.strip()
    if not target:
        raise HTTPException(status_code=400, detail="Search query field cannot be empty")
    status_verdict = database.lookup_verification(target)
    return {"query": target, "verification_status": status_verdict}
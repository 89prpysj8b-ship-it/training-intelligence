
import os
import secrets
from urllib.parse import urlencode

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse

app = FastAPI(title="Training Intelligence")

BASE_URL = "https://training-intelligence-1z8a.onrender.com"
REDIRECT_URI = BASE_URL + "/auth/whoop/callback"

AUTH_URL = "https://api.prod.whoop.com/oauth/oauth2/auth"

SCOPES = (
    "read:recovery read:cycles read:sleep "
    "read:workout read:profile offline"
)

@app.get("/")
def home():
    return {
        "app": "Training Intelligence",
        "status": "online",
        "whoop": "not_connected"
    }

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/auth/whoop")
def whoop_login():
    client_id = os.getenv("WHOOP_CLIENT_ID")

    if not client_id:
        raise HTTPException(503, "WHOOP not configured")

    state = secrets.token_urlsafe(6)[:8]

    params = {
        "client_id": client_id,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": SCOPES,
        "state": state,
    }

    response = RedirectResponse(
        AUTH_URL + "?" + urlencode(params)
    )

    response.set_cookie(
        "whoop_oauth_state",
        state,
        max_age=600,
        secure=True,
        httponly=True,
        samesite="lax",
    )

    return response

@app.get("/auth/whoop/callback")
def whoop_callback(request: Request):
    error = request.query_params.get("error")

    if error:
        allowed_errors = {
            "access_denied",
            "invalid_request",
            "invalid_scope",
            "unauthorized_client",
            "server_error",
            "temporarily_unavailable",
        }

        safe_error = (
            error if error in allowed_errors
            else "unknown_oauth_error"
        )

        return {"whoop_error": safe_error}


    received = request.query_params.get("state")
    expected = request.cookies.get("whoop_oauth_state")
    code = request.query_params.get("code")

    if not expected or not received:
        raise HTTPException(400, "Missing OAuth state")

    if not secrets.compare_digest(received, expected):
        raise HTTPException(400, "Invalid OAuth state")

    if not code:
        raise HTTPException(400, "Missing authorization code")

    response = HTMLResponse(
        "<h2>WHOOP authorization callback received.</h2>"
        "<p>State verified. Token exchange is not enabled yet.</p>"
    )

    response.delete_cookie("whoop_oauth_state")
    return response

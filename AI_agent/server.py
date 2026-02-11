"""
BINGO SKARAB AI - Backend Server
Flask application for AI-powered project analysis and query system.
"""
from __future__ import annotations

import json
import logging
import os
import secrets
from collections import deque
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode

import requests
from dotenv import load_dotenv
from flask import (
    Flask,
    Response,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)
from flask_cors import CORS
from werkzeug.middleware.proxy_fix import ProxyFix

from ai_backend import AIAssistant

# Load environment variables from .env file
env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)

# ============================================================================
# CONFIGURATION
# ============================================================================

# Logging configuration
log_level = os.getenv("LOG_LEVEL", "INFO")
log_file = os.getenv("LOG_FILE", "logs/app.log")
log_file_path = Path(log_file)
if not log_file_path.is_absolute():
    log_file_path = Path(__file__).parent / log_file_path
log_file_path.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=getattr(logging, log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(log_file_path, encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)
logging.getLogger("werkzeug").setLevel(logging.WARNING)

# GitHub OAuth configuration
github_client_id = os.getenv("GITHUB_CLIENT_ID", "")
github_client_secret = os.getenv("GITHUB_CLIENT_SECRET", "")
github_team = os.getenv("GITHUB_TEAM", "")
require_login = os.getenv("REQUIRE_LOGIN", "true").lower() == "true"

# Project configuration
project_root = os.getenv("PROJECT_ROOT", "../")
tokens_file = os.getenv("TOKENS_FILE", "logs/token_totals.json")
tokens_file_path = Path(tokens_file)
if not tokens_file_path.is_absolute():
    tokens_file_path = Path(__file__).parent / tokens_file_path
tokens_file_path.parent.mkdir(parents=True, exist_ok=True)

# ============================================================================
# FLASK APP INITIALIZATION
# ============================================================================

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
app.secret_key = os.getenv("FLASK_SECRET_KEY", os.getenv("SECRET_KEY", "change-me"))

# Configure ProxyFix middleware to handle reverse proxy headers correctly
# This allows Flask to understand the correct host, scheme, and script name from the nginx proxy
app.wsgi_app = ProxyFix(
    app.wsgi_app,
    x_for=1,              # Trust X-Forwarded-For header (1 proxy level)
    x_proto=1,            # Trust X-Forwarded-Proto header
    x_host=1,             # Trust X-Forwarded-Host header
    x_port=1,             # Trust X-Forwarded-Port header
    x_prefix=1,           # Trust X-Script-Name header (for path prefix)
)

# Initialize AI Assistant
ai_assistant = AIAssistant(project_root=project_root)

# ============================================================================
# HELPER FUNCTIONS FOR URL GENERATION WITH BASE PATH
# ============================================================================

def get_base_path():
    """Get the base path from X-Script-Name header for use in URL generation."""
    return request.headers.get('X-Script-Name', '')


def url_for_with_prefix(endpoint, **kwargs):
    """Generate URL with base path prefix for reverse proxy scenarios.
    
    When the app is served under a path prefix (e.g., /app/skarab-ai),
    this function ensures generated URLs include that prefix.
    """
    base_path = get_base_path()
    url = url_for(endpoint, **kwargs)
    if base_path and url.startswith(base_path):
        return url
    
    # If _external=True was used, url will be absolute with scheme/host
    # We need to insert the base path after the domain
    if url.startswith('http'):
        from urllib.parse import urlparse, urlunparse
        parsed = urlparse(url)
        if base_path and parsed.path.startswith(base_path):
            new_path = parsed.path
        else:
            new_path = base_path + parsed.path
        return urlunparse((parsed.scheme, parsed.netloc, new_path, parsed.params, parsed.query, parsed.fragment))
    else:
        # Relative URL - just prepend the base path
        return base_path + url

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


def _load_stats(file_path: Path) -> dict:
    """Load token statistics from JSON file."""
    if not file_path.exists():
        return {"total_tokens": 0, "per_user": {}, "last_logins": []}
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {
            "total_tokens": int(data.get("total_tokens", 0)),
            "per_user": data.get("per_user", {}),
            "last_logins": data.get("last_logins", []),
        }
    except Exception as e:
        logger.error(f"Error loading stats: {e}")
        return {"total_tokens": 0, "per_user": {}, "last_logins": []}


def _save_stats(file_path: Path, data: dict) -> None:
    """Save token statistics to JSON file atomically."""
    try:
        tmp_path = file_path.with_suffix(".tmp")
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        tmp_path.replace(file_path)
    except Exception as e:
        logger.error(f"Error saving stats: {e}")


def _build_tree(base_path: Path, relative_base: str) -> list[dict]:
    """Build a file tree structure recursively."""
    items: list[dict] = []
    if not base_path.exists():
        return items
    
    for entry in sorted(
        base_path.iterdir(), key=lambda p: (p.is_file(), p.name.lower())
    ):
        if entry.name.startswith("."):
            continue
        
        rel_path = f"{relative_base}/{entry.name}" if relative_base else entry.name
        
        if entry.is_dir():
            items.append(
                {
                    "name": entry.name,
                    "type": "dir",
                    "path": rel_path,
                    "children": _build_tree(entry, rel_path),
                }
            )
        else:
            items.append({"name": entry.name, "type": "file", "path": rel_path})
    
    return items


def _tail_lines(file_path: Path, limit: int = 200) -> list[str]:
    """Get the last N lines from a file."""
    if not file_path.exists():
        return []
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return list(deque(f, maxlen=limit))
    except Exception as e:
        logger.error(f"Error reading log file: {e}")
        return []


# Load initial stats
stats = _load_stats(tokens_file_path)
total_tokens = int(stats.get("total_tokens", 0))

# ============================================================================
# ROUTES - STATIC & ASSETS
# ============================================================================


# ============================================================================
# ROUTES - STATIC & ASSETS
# ============================================================================


@app.route("/")
def index():
    """Serve the main HTML page."""
    return render_template("index.html")


@app.route("/assets/<path:filename>")
def serve_assets(filename: str):
    """Serve static assets (CSS, JS, images)."""
    assets_dir = Path(__file__).parent / "templates" / "assets"
    return send_from_directory(assets_dir, filename)


# ============================================================================
# ROUTES - DATA API
# ============================================================================


@app.route("/file_tree", methods=["GET"])
def file_tree():
    """Get the file tree structure for the project."""
    base_root = Path(project_root).resolve()
    roots = ["bitstream", "src", "Nota_tecnica_SKARAB"]
    tree = []
    
    for root_name in roots:
        root_path = base_root / root_name
        tree.append(
            {
                "name": root_name,
                "type": "dir",
                "path": root_name,
                "children": _build_tree(root_path, root_name),
            }
        )
    
    return jsonify({"tree": tree})


@app.route("/warning", methods=["GET"])
def get_warning():
    """Serve warning.md content for modal on startup."""
    warning_file = Path(__file__).parent / "warning.md"
    if not warning_file.exists():
        return jsonify({"content": ""})
    
    try:
        with open(warning_file, "r", encoding="utf-8") as f:
            content = f.read()
        return jsonify({"content": content})
    except Exception as e:
        logger.error(f"Error reading warning file: {e}")
        return jsonify({"content": ""})


@app.route("/logs", methods=["GET"])
def logs():
    """Get application logs."""
    limit = int(request.args.get("limit", 200))
    lines = _tail_lines(log_file_path, limit=limit)
    return jsonify({"lines": [line.rstrip("\n") for line in lines]})


@app.route("/stats", methods=["GET"])
def stats_endpoint():
    """Get token usage statistics."""
    return jsonify(
        {
            "total_tokens": stats.get("total_tokens", 0),
            "per_user": stats.get("per_user", {}),
            "last_logins": stats.get("last_logins", []),
        }
    )


# ============================================================================
# ROUTES - AUTHENTICATION
# ============================================================================
# ============================================================================
# ROUTES - AUTHENTICATION
# ============================================================================


@app.route("/auth/login")
def auth_login():
    """Initiate GitHub OAuth login flow."""
    if not github_client_id or not github_client_secret:
        return jsonify({"error": "OAuth não configurado"}), 500
    
    state = secrets.token_urlsafe(16)
    session["oauth_state"] = state
    
    params = urlencode(
        {
            "client_id": github_client_id,
            "redirect_uri": url_for_with_prefix("auth_callback", _external=True),
            "scope": "read:org user:email",
            "state": state,
        }
    )
    
    return redirect(f"https://github.com/login/oauth/authorize?{params}")


@app.route("/auth/callback")
def auth_callback():
    """Handle GitHub OAuth callback."""
    code = request.args.get("code", "")
    state = request.args.get("state", "")
    
    if not code or not state or state != session.get("oauth_state"):
        return jsonify({"error": "OAuth inválido"}), 400

    # Exchange code for access token
    try:
        token_resp = requests.post(
            "https://github.com/login/oauth/access_token",
            headers={"Accept": "application/json"},
            data={
                "client_id": github_client_id,
                "client_secret": github_client_secret,
                "code": code,
            },
            timeout=15,
        )
        token_data = token_resp.json()
        access_token = token_data.get("access_token")
        
        if not access_token:
            return jsonify({"error": "Falha no token OAuth"}), 400
    except Exception as e:
        logger.error(f"Error getting access token: {e}")
        return jsonify({"error": "Erro ao obter token"}), 500

    # Get user information
    try:
        user_resp = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=15,
        )
        user_data = user_resp.json()
        login = user_data.get("login")
    except Exception as e:
        logger.error(f"Error getting user info: {e}")
        return jsonify({"error": "Erro ao obter informações do usuário"}), 500

    # Check team membership if required
    if github_team:
        try:
            teams_resp = requests.get(
                "https://api.github.com/user/teams",
                headers={"Authorization": f"Bearer {access_token}"},
                timeout=15,
            )
            teams_data = teams_resp.json()
            in_team = any(team.get("slug") == github_team for team in teams_data)
            
            if not in_team:
                return jsonify({"error": "Usuário não pertence ao time autorizado"}), 403
        except Exception as e:
            logger.error(f"Error checking team membership: {e}")
            return jsonify({"error": "Erro ao verificar time"}), 500

    # Store user in session
    session["user"] = {
        "login": login,
        "name": user_data.get("name") or login,
        "avatar": user_data.get("avatar_url"),
        "id": user_data.get("id"),
    }
    
    logger.info(f"User logged in: {login}")
    return redirect(url_for_with_prefix("index"))


@app.route("/auth/logout")
def auth_logout():
    """Logout the current user."""
    user = session.get("user")
    if user:
        logger.info(f"User logged out: {user.get('login')}")
    session.clear()
    return redirect(url_for_with_prefix("index"))


@app.route("/auth/me")
def auth_me():
    """Get current authenticated user information."""
    return jsonify({"user": session.get("user")})


# ============================================================================
# ROUTES - AI QUERIES
# ============================================================================
# ============================================================================
# ROUTES - AI QUERIES
# ============================================================================


@app.route("/ask", methods=["POST"])
def ask_question():
    """Handle user questions with non-streaming response."""
    try:
        data = request.get_json() or {}
        question = data.get("question", "")
        selected_files = data.get("files", [])
        user = session.get("user")
        login = user.get("login") if user else "anon"

        # Check authentication if required
        if require_login and not user:
            return jsonify({"error": "Login obrigatório"}), 401

        if not question:
            return jsonify({"error": "No question provided"}), 400

        # Add selected files to question context
        if selected_files:
            files_block = "\n".join(f"- {path}" for path in selected_files)
            question = f"{question}\n\nArquivos/pastas selecionados:\n{files_block}"

        # Query the AI assistant
        response = ai_assistant.query_ai(question, selected_files=selected_files)

        if isinstance(response, dict) and response.get("error"):
            return jsonify({"error": response["error"]}), 500

        answer = response.get("answer") if isinstance(response, dict) else response
        usage = response.get("usage", {}) if isinstance(response, dict) else {}
        tokens = int(usage.get("total_tokens", 0))

        # Update token statistics
        global total_tokens, stats
        total_tokens += tokens
        stats["total_tokens"] = total_tokens
        
        per_user = stats.get("per_user", {})
        per_user[login] = int(per_user.get(login, 0)) + tokens
        stats["per_user"] = per_user
        
        last_logins = stats.get("last_logins", [])
        last_logins.append(
            {
                "login": login,
                "ts": datetime.utcnow().isoformat() + "Z",
                "tokens": tokens,
            }
        )
        stats["last_logins"] = last_logins[-5:]
        
        _save_stats(tokens_file_path, stats)
        logger.info(f"Query from {login}: {tokens} tokens, total: {total_tokens}")

        return jsonify({"question": question, "answer": answer})
        
    except Exception as e:
        logger.error(f"Error processing question: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route("/ask_stream", methods=["POST"])
def ask_question_stream():
    """Handle user questions with streaming response."""
    try:
        data = request.get_json() or {}
        question = data.get("question", "")
        selected_files = data.get("files", [])
        user = session.get("user")
        login = user.get("login") if user else "anon"

        # Check authentication if required
        if require_login and not user:
            def error_generator():
                yield "data: Error: Login obrigatório\n\n"
            return Response(error_generator(), content_type="text/event-stream")

        if not question:
            def error_generator():
                yield "data: Error: No question provided\n\n"
            return Response(error_generator(), content_type="text/event-stream")

        # Add selected files to question context
        if selected_files:
            files_block = "\n".join(f"- {path}" for path in selected_files)
            question = f"{question}\n\nArquivos/pastas selecionados:\n{files_block}"

        logger.info(f"Streaming query from {login}")

        # Stream the AI assistant response
        return Response(
            ai_assistant.query_ai_stream(question, selected_files=selected_files),
            content_type="text/event-stream",
        )

    except Exception as e:
        logger.error(f"Error processing streaming question: {str(e)}", exc_info=True)
        
        def error_generator():
            yield f"data: Error: {str(e)}\n\n"
        
        return Response(error_generator(), content_type="text/event-stream")


# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    
    logger.info(f"Starting BINGO SKARAB AI server on port {port}")
    logger.info(f"Debug mode: {debug}")
    logger.info(f"Login required: {require_login}")
    
    app.run(host="0.0.0.0", port=port, debug=debug)

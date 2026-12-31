"""Authorization shared by the academic API and printable records."""
from base64 import b64decode
from collections import deque
from hmac import compare_digest
import re
from threading import Lock
from time import monotonic

from fastapi import HTTPException, Request
from firebase_admin import auth

from app.config import settings
from app.firebase import get_mobile_app

_lock = Lock()
_windows = {}


def limit(bucket: str, identity: str, count: int):
    """Bound work per API caller, plus a process-wide cap on provider calls."""
    now = monotonic()
    with _lock:
        if len(_windows) > 4096:
            for key in list(_windows):
                if not _windows[key] or _windows[key][-1] <= now - 60:
                    del _windows[key]
            if len(_windows) > 4096 and (bucket, identity) not in _windows:
                raise HTTPException(429, "Please try again in a minute.")
        events = _windows.setdefault((bucket, identity), deque())
        while events and events[0] <= now - 60:
            events.popleft()
        if len(events) >= count:
            raise HTTPException(429, "Please try again in a minute.", headers={"Retry-After": "60"})
        events.append(now)


def client(request: Request):
    return request.client.host if request.client else "unknown"


def mobile(request: Request) -> dict:
    scheme, _, token = request.headers.get("authorization", "").partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise HTTPException(401, "Please sign in.")
    try:
        return auth.verify_id_token(token.strip(), app=get_mobile_app())
    except Exception as error:
        raise HTTPException(401, "Sign in again to continue.") from error


def _dashboard(request: Request):
    # Browser dashboard uses the configured server login. Cross-origin forms
    # cannot add our custom header. Basic credentials never authorize mobile admin routes.
    scheme, _, encoded = request.headers.get("authorization", "").partition(" ")
    if scheme.lower() == "basic" and settings.admin_password and settings.admin_username:
        try:
            supplied = b64decode(encoded, validate=True)
        except ValueError:
            supplied = b""
        expected = f"{settings.admin_username}:{settings.admin_password}".encode()
        if compare_digest(supplied, expected):
            return
    limit("dashboard", client(request), 10)
    raise HTTPException(401, "Dashboard sign-in required.",
                        headers={"WWW-Authenticate": 'Basic realm="AICC dashboard", charset="UTF-8"'})


def academic_access(request: Request):
    if request.headers.get("x-aicc-dashboard") == "1":
        return _dashboard(request)
    if (request.url.path.startswith("/students/") and request.method == "GET"
            and request.headers.get("sec-fetch-site") == "same-origin"
            and not request.headers.get("authorization", "").lower().startswith("bearer ")):
        return _dashboard(request)
    claims = mobile(request)
    if claims.get("admin") is True:
        return
    sid = request.path_params.get("student_id", "")
    email = str(claims.get("email", "")).casefold()
    owner = bool(re.fullmatch(r"[a-zA-Z]{2}[0-9]{2}-[a-zA-Z]+-[0-9]{3}", sid)) and email in {
        sid.casefold()+"@lgu.edu.pk", sid.casefold()+"@aicc-demo.local"
    }
    allowed = request.method == "GET" or request.scope["endpoint"].__name__ in {
        "register_push_token", "unregister_push_token", "update_notification"
    }
    if not owner or not allowed:
        raise HTTPException(403, "This record is restricted.")

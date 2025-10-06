import json
import logging
import time
import uuid
from typing import Any, Callable, Iterable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from sqlalchemy.orm import sessionmaker
from app.core.security import decode_token
from app.repositories.audit_repo import AuditRepo
from app.models.audit_log import AuditLog

logger = logging.getLogger(__name__)

REDACT_KEYS: set[str] = {
    "password",
    "old_password",
    "new_password",
    "confirm_password",
    "token",
    "access_token",
    "refresh_token",
    "secret",
    "api_key",
    "authorization",
}


def _get_correlation_id(request: Request) -> str:
    incoming = (
        request.headers.get("x-request-id")
        or request.headers.get("x-correlation-id")
        or request.headers.get("x-amzn-trace-id")
    )
    return incoming or uuid.uuid4().hex


def _client_ip(request: Request) -> str | None:
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()
    rip = request.headers.get("x-real-ip")
    if rip:
        return rip.strip()
    if request.client:
        return request.client.host
    return None


def _redact(obj: Any) -> Any:
    try:
        if isinstance(obj, dict):
            return {k: ("***" if k.lower() in REDACT_KEYS else _redact(v)) for k, v in obj.items()}
        if isinstance(obj, list):
            return [_redact(v) for v in obj]
        return obj
    except Exception:
        return obj


async def _read_body_preserve(request: Request) -> bytes:
    body = await request.body()

    async def receive():
        return {"type": "http.request", "body": body, "more_body": False}
    request._receive = receive
    return body


class AuditMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        *,
        enabled: bool = True,
        methods: Iterable[str] = ("POST", "PUT", "PATCH", "DELETE"),
        include_paths: Iterable[str] | None = None,
        exclude_paths: Iterable[str] | None = None,
        max_body_bytes: int = 2048,
        log_response_body: bool = False,
        save_to_db: bool = False,
        db_sessionmaker: sessionmaker | None = None,
        token_decoder: Callable[[str], dict] | None = None,
    ):
        super().__init__(app)
        self.enabled = enabled
        self.methods = {m.upper() for m in methods}
        self.include_paths = set(include_paths or [])
        self.exclude_paths = set(exclude_paths or [])
        self.max_body_bytes = max_body_bytes
        self.log_response_body = log_response_body

        self.save_to_db = save_to_db
        self.db_sessionmaker = db_sessionmaker
        self.token_decoder = token_decoder or decode_token
        self._allowed_db_keys = set(AuditLog.__table__.columns.keys())

    def _should_audit(self, req: Request) -> bool:
        if not self.enabled:
            return False
        if req.method.upper() not in self.methods:
            return False
        path = req.url.path
        if self.include_paths and path not in self.include_paths:
            return False
        if path in self.exclude_paths:
            return False
        return True

    def _save_to_db_safe(self, log_obj: dict[str, Any]) -> None:
        if not (self.save_to_db and self.db_sessionmaker is not None):
            return
        try:
            db_data = {k: v for k, v in log_obj.items() if k in self._allowed_db_keys}
            with self.db_sessionmaker() as db:
                AuditRepo.create(db, db_data)
        except Exception as e:
            logger.warning("Audit DB save failed: %r", e)

    async def dispatch(self, request: Request, call_next: Callable[..., Any]):
        if not self._should_audit(request):
            return await call_next(request)

        started = time.perf_counter()
        corr_id = _get_correlation_id(request)
        ip = _client_ip(request)
        ua = request.headers.get("user-agent")
        method = request.method.upper()
        path = request.url.path
        auth = request.headers.get("authorization") or ""
        user_id: int | None = None
        if auth.lower().startswith("bearer "):
            token = auth.split(" ", 1)[1].strip()
            try:
                payload = self.token_decoder(token)
                sub = payload.get("sub")
                if sub is not None:
                    user_id = int(sub)
            except Exception:
                user_id = None

        try:
            raw_body = await _read_body_preserve(request)
            body_preview = raw_body[: self.max_body_bytes]
            body_json: dict | None = None
            if body_preview:
                try:
                    parsed = json.loads(body_preview.decode("utf-8"))
                    body_json = _redact(parsed)
                except Exception:
                    body_json = {"_non_json_preview": body_preview.decode("utf-8", errors="replace")}
        except Exception:
            body_json = {"_read_error": True}

        try:
            response: Response = await call_next(request)
            status_code = response.status_code
            resp_body: dict | str | None = None
            if self.log_response_body:
                try:
                    if hasattr(response, "body_iterator"):
                        resp_body = "<streaming>"
                    else:
                        raw_resp = getattr(response, "body", None)
                        if isinstance(raw_resp, (bytes, bytearray)):
                            try:
                                resp_body = json.loads(raw_resp.decode("utf-8"))
                            except Exception:
                                resp_body = raw_resp[: self.max_body_bytes].decode("utf-8", errors="replace")
                        else:
                            resp_body = "<unavailable>"
                except Exception:
                    resp_body = "<unavailable>"
        except Exception as exc:
            status_code = 500
            resp_body = {"error": str(exc)}
            duration_ms = round((time.perf_counter() - started) * 1000, 2)
            log_obj: dict[str, Any] = {
                "type": "audit",
                "correlation_id": corr_id,
                "user_id": user_id,
                "ip": ip,
                "ua": ua,
                "method": method,
                "path": path,
                "status": status_code,
                "duration_ms": duration_ms,
                "request_body": body_json,
                "response_body": resp_body,
            }

            self._save_to_db_safe(log_obj)
            logger.info(json.dumps(log_obj, default=str))
            raise

        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        log_obj2: dict[str, Any] = {
            "type": "audit",
            "correlation_id": corr_id,
            "user_id": user_id,
            "ip": ip,
            "ua": ua,
            "method": method,
            "path": path,
            "status": status_code,
            "duration_ms": duration_ms,
            "request_body": body_json,
        }
        if self.log_response_body:
            log_obj2["response_body"] = resp_body

        self._save_to_db_safe(log_obj2)
        logger.info(json.dumps(log_obj2, default=str))

        response.headers.setdefault("X-Request-ID", corr_id)
        return response
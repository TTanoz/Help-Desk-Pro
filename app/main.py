import logging
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.middleware.audit_middleware import AuditMiddleware
from app.db.session import get_sessionmaker
from app.routers import (
    auth,
    users,
    tickets,
    comments,
    attachments,
    attachments_delete,
    metrics,
)


from app.models.user import User
from app.core.security import hash_pw
from app.models.enums import Roles

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger("app")

SessionMaker = get_sessionmaker()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 HelpDeskPro starting up...")
    try:
        with SessionMaker() as db:
            admin_exists = db.query(User).filter(User.role == Roles.admin).first()
            if not admin_exists:
                logger.info("🧑‍💼 No admin found — creating default admin account...")
                default_admin = User(
                    username="admin",
                    password_hash=hash_pw("admin123"),
                    role=Roles.admin,
                )
                db.add(default_admin)
                db.commit()
                logger.info("✅ Default admin created: username=admin password=admin123")
    except Exception as e:
        logger.exception("Admin init failed: %s", e)

    yield
    logger.info("🛑 HelpDeskPro shutting down...")

app = FastAPI(
    title="HelpDeskPro API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    AuditMiddleware,
    methods=("POST", "PUT", "PATCH", "DELETE"),
    exclude_paths={"/auth/login", "/auth/register", "/auth/change-password-initial"},
    max_body_bytes=2048,
    log_response_body=False,
    save_to_db=True,
    db_sessionmaker=SessionMaker,
)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail, "path": request.url.path})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"detail": exc.errors(), "path": request.url.path})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Internal Server Error", "path": request.url.path})


@app.get("/", tags=["meta"])
async def root() -> dict[str, Any]:
    return {"status": "ok", "service": "helpdeskpro", "version": "1.0.0"}


@app.get("/health", tags=["meta"])
async def health() -> dict[str, Any]:
    return {"status": "healthy"}


@app.get("/version", tags=["meta"])
async def version() -> dict[str, Any]:
    return {"version": "1.0.0"}


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tickets.router)
app.include_router(comments.router)
app.include_router(attachments.router)
app.include_router(attachments_delete.del_router)
app.include_router(metrics.router)
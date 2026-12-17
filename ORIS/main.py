import os
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import time

from db import init_db, close_db

from chatbot import router as chatbot_router
from employee import router as employee_router
from department import router as dept_router
from company import router as company_router
from hr import router as hr_router
from auth import router as auth_router


# =========================================
# LOGGING CONFIGURATION
# =========================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)

logger = logging.getLogger("ORIS")


# =========================================
# LIFESPAN
# =========================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    # =====================================
    # STARTUP
    # =====================================

    logger.info("=========================================")
    logger.info("ORIS Application Starting...")
    logger.info("=========================================")

    try:

        # Initialize database tables
        await init_db()

        logger.info("Database initialized successfully.")

    except Exception as e:

        logger.exception(
            "Database initialization failed: %s",
            str(e)
        )

        raise

    yield

    # =====================================
    # SHUTDOWN
    # =====================================

    logger.info("=========================================")
    logger.info("ORIS Application Shutting Down...")
    logger.info("=========================================")

    try:

        await close_db()

        logger.info("Database connection closed.")

    except Exception as e:

        logger.exception(
            "Error while closing database: %s",
            str(e)
        )


# =========================================
# FASTAPI APPLICATION
# =========================================

app = FastAPI(
    title="ORIS - Organization Information Retrieval System",
    description="FastAPI version of ORIS",
    version="1.0",
    lifespan=lifespan
)


# =========================================
# EXCEPTION HANDLER 1
# 404 - NOT FOUND
# =========================================

@app.exception_handler(404)
async def not_found_exception_handler(
    request: Request,
    exc
):

    logger.warning(
        "404 Not Found - %s %s",
        request.method,
        request.url.path
    )

    return JSONResponse(
        status_code=404,
        content={
            "success": False,
            "message": "The requested resource was not found.",
            "path": request.url.path
        }
    )


# =========================================
# EXCEPTION HANDLER 2
# VALIDATION ERROR
# =========================================

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):

    logger.warning(
        "Validation error - %s %s - %s",
        request.method,
        request.url.path,
        exc.errors()
    )

    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "message": "Invalid request data.",
            "errors": exc.errors()
        }
    )


# =========================================
# EXCEPTION HANDLER 3
# GENERAL EXCEPTION
# =========================================

@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request,
    exc: Exception
):

    logger.exception(
        "Unhandled exception - %s %s - %s",
        request.method,
        request.url.path,
        str(exc)
    )

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error."
        }
    )


# =========================================
# MIDDLEWARE
# =========================================

@app.middleware("http")
async def request_timer_middleware(
    request: Request,
    call_next
):

    start_time = time.time()

    try:

        # Send request to the actual API
        response = await call_next(request)

        # Calculate processing time
        process_time = time.time() - start_time

        # Add processing time to response header
        response.headers["X-Process-Time"] = (
            f"{process_time:.4f}"
        )

        # Log request information
        logger.info(
            "%s %s -> %s -> %.4f seconds",
            request.method,
            request.url.path,
            response.status_code,
            process_time
        )

        return response

    except Exception as e:

        process_time = time.time() - start_time

        logger.exception(
            "%s %s -> ERROR -> %.4f seconds -> %s",
            request.method,
            request.url.path,
            process_time,
            str(e)
        )

        raise


# =========================================
# INCLUDE ROUTERS
# =========================================

# Authentication
app.include_router(auth_router)

# Protected APIs
app.include_router(employee_router)
app.include_router(dept_router)
app.include_router(company_router)
app.include_router(hr_router)

# Chatbot
app.include_router(chatbot_router)


# =========================================
# HOME
# =========================================

@app.get("/")
async def home():

    logger.info("GET / - Home endpoint accessed")

    return {
        "message": "Welcome to ORIS",
        "application": "Organization Information Retrieval System",
        "version": "1.0",

        "endpoints": {
            "employees": "/employees/",
            "departments": "/departments/",
            "companies": "/companies/",
            "hr": "/hr/",
            "login": "/auth/login",
            "chatbot": "/chatbot/"
        },

        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc"
        }
    }

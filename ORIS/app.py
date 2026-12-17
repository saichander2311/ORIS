from contextlib import asynccontextmanager
import time

from fastapi import FastAPI, Request

from db import init_db, close_db

from auth import router as auth_router
from employee import router as employee_router
from department import router as department_router
from company import router as company_router
from hr import router as hr_router
from chatbot import router as chatbot_router





# =========================================================
# APPLICATION LIFESPAN
# =========================================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    print("ORIS Application Starting...")

    try:
        await init_db()
        print("Database initialized successfully.")

    except Exception as e:
        print(f"Database initialization failed: {e}")
        raise

    yield

    print("ORIS Application Shutting Down...")

    await close_db()

    print("Database connection closed.")


# =========================================================
# FASTAPI APPLICATION
# =========================================================

app = FastAPI(
    title="ORIS - Organization Information Retrieval System",
    description="FastAPI version of ORIS",
    version="1.0",
    lifespan=lifespan
)


# =========================================================
# PROCESS TIME MIDDLEWARE
# =========================================================

@app.middleware("http")
async def process_time_middleware(
    request: Request,
    call_next
):

    start_time = time.time()

    response = await call_next(request)

    process_time = time.time() - start_time

    response.headers["X-Process-Time"] = str(
        round(process_time, 4)
    )

    print(
        f"{request.method} "
        f"{request.url.path} "
        f"-> {response.status_code} "
        f"({process_time:.4f}s)"
    )

    return response


# =========================================================
# ROOT API
# =========================================================

@app.get("/")
async def root():

    return {
        "message": "ORIS API is running successfully",
        "application": "Organization Information Retrieval System",
        "version": "1.0",
        "docs": "/docs"
    }


# =========================================================
# API ROUTERS
# =========================================================

app.include_router(
    auth_router
)

app.include_router(
    employee_router
)

app.include_router(
    department_router
)

app.include_router(
    company_router
)

app.include_router(
    hr_router
)

app.include_router(
    chatbot_router
)


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
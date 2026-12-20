from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from api.v1.router import api_router
from api.limiter import limiter
from database.session import get_db
from services.base import ConflictError


app = FastAPI(title="CropSphere API")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.include_router(api_router)


@app.exception_handler(ConflictError)
async def handle_conflict(request: Request, error: ConflictError) -> JSONResponse:
	return JSONResponse(status_code=409, content={"detail": str(error)})


@app.get("/health/database")
def database_health(db: Session = Depends(get_db)) -> dict[str, str]:
	db.execute(text("SELECT 1"))
	return {"database": "connected"}

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from api.v1.router import api_router
from database.session import get_db


app = FastAPI(title="CropSphere API")
app.include_router(api_router)


@app.get("/health/database")
def database_health(db: Session = Depends(get_db)) -> dict[str, str]:
	db.execute(text("SELECT 1"))
	return {"database": "connected"}

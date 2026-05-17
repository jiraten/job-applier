from fastapi import APIRouter, Depends, HTTPException, status
from app.api.deps import get_db
from app.core.db import AsyncDB
from app.models.classes import JobCreate, SuccessResponse
from app.log.logger import logger

router = APIRouter()

@router.post("/",response_model=SuccessResponse, status_code=status.HTTP_201_CREATED)
async def create_job(job: JobCreate, db: AsyncDB = Depends(get_db)):
    try:
        job_id = await db.save_job(job)
        logger.info(f"Successfully saved job '{job.title}' with ID {job_id}")
        return {"message": f"Job '{job.title}' successfully added", "id": job_id}
    except Exception as e:
        logger.error(f"Failed to save job '{job.title}': {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
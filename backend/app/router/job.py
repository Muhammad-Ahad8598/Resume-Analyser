from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.database import get_db        # relative import
from ..models.recuiter import JobDescription  # relative import
from ..services.recuiterutils import save_uploaded_file


router = APIRouter(prefix="/jobs", tags=["Jobs"])

@router.post("/create")
async def create_job(
    job_title: str,
    job_description_file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    jd_text = (await job_description_file.read()).decode("utf-8")
    jd_obj = JobDescription(title=job_title, content=jd_text)
    db.add(jd_obj)
    await db.commit()
    await db.refresh(jd_obj)
    return {"job_id": jd_obj.id, "title": jd_obj.title}

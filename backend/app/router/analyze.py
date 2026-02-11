
# from fastapi import APIRouter, UploadFile, File, Form, HTTPException
# from app.services.analyzer import ResumeAnalyzer
# from app.schemas.analysis import AnalysisResult

# router = APIRouter()

# @router.post("/analyze", response_model=AnalysisResult)
# async def analyze_resume(
#     file: UploadFile = File(None),
#     text: str = Form(None),
#     job_description: str = Form(None),
#     industry: str = Form(None),
# ):
#     try:
#         file_content = await file.read() if file else None
#         async with ResumeAnalyzer() as analyzer:
#             return await analyzer.analyze_resume(
#                 file_content=file_content,
#                 text=text,
#                 job_description=job_description,
#                 industry=industry,
#             )
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))



from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.services.analyzer import ResumeAnalyzer

router = APIRouter()

@router.post("/analyze", tags=["Analyze"])  # remove response_model to avoid Pydantic validation errors
async def analyze_resume(
    file: UploadFile = File(None),
    text: str = Form(None),
    job_description: str = Form(None),
    industry: str = Form(None),
):
    try:
        file_content = await file.read() if file else None
        async with ResumeAnalyzer() as analyzer:
            result = await analyzer.analyze_resume(
                file_content=file_content,
                text=text,
                job_description=job_description,
                industry=industry,
            )
            return result  # returns the dict directly
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

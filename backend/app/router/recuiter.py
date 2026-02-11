# from fastapi import APIRouter, UploadFile, File, Form
# from typing import List
# from ..services.recuiter.resume_parser import parse_resume
# from ..services.recuiter.scoring import score_resume
# from ..services.recuiterutils import save_uploaded_file, create_zip, cleanup_files

# router = APIRouter(prefix="/resumes", tags=["Resumes"])

# @router.post("/analyze")
# async def analyze_resumes(
#     job_title: str = Form(...),
#     job_description: str = Form(...),
#     resumes: List[UploadFile] = File(...)
# ):
#     ranked_resumes = []
#     temp_files = []

#     for resume in resumes:
#         path = save_uploaded_file(resume)
#         temp_files.append(path)
#         text, contact_info = await parse_resume(resume)
#         score_data = score_resume(text, job_description)

#         ranked_resumes.append({
#             "rank": 0,
#             "file_name": resume.filename,
#             **score_data,
#             "extracted_contact_info": contact_info
#         })

#     # Rank by overall_score
#     ranked_resumes.sort(key=lambda x: x["overall_score"], reverse=True)
#     for idx, r in enumerate(ranked_resumes, start=1):
#         r["rank"] = idx

#     # Return results with temporary file paths for download if needed
#     return {
#         "job_title": job_title,
#         "resumes": ranked_resumes,
#         "temp_files": temp_files
#     }

# @router.post("/download-shortlist")
# async def download_shortlist(resume_files: List[str] = Form(...)):
#     zip_path = create_zip(resume_files, zip_name="shortlisted_resumes.zip")
#     # Cleanup original temp resumes
#     cleanup_files(resume_files)
#     return {"zip_file": zip_path}












# from fastapi import APIRouter, UploadFile, File, Form
# from typing import List
# from ..services.recuiter.resume_parser import parse_resume
# from ..services.recuiter.scoring import score_resume
# from ..services.recuiterutils import save_uploaded_file, create_zip, cleanup_files




# router = APIRouter(prefix="/resumes", tags=["Resumes"])

# @router.post("/analyze")
# async def analyze_resumes(
#     job_title: str = Form(...),
#     job_description: str = Form(...),
#     resumes: List[UploadFile] = File(...)
# ):
#     ranked_resumes = []
#     temp_files = []

#     for resume in resumes:
#         # Save file temporarily
#         path = save_uploaded_file(resume)
#         temp_files.append(path)

#         # Parse resume text and contact info
#         text, contact_info = await parse_resume(resume)

#         # Calculate score
#         score_data = score_resume(text, job_description)

#         # Determine red flags
#         red_flags = []
#         if "job hopping" in text.lower():
#             red_flags.append("Job hopping")
#         if "gap" in text.lower():
#             red_flags.append("Employment gap")

#         ranked_resumes.append({
#             "file_name": resume.filename,
#             "name": resume.filename.split('.')[0],  # Replace with parsed candidate name if available
#             "score": score_data.get("overall_score", 0),
#             "skills_match": f"{score_data.get('matched_skills', 0)}/{score_data.get('total_skills', 0)}",
#             "experience": score_data.get("experience_years", 0),
#             "red_flags": ", ".join(red_flags) if red_flags else "None",
#             "rank": 0
#         })

#     # Sort and assign ranks
#     ranked_resumes.sort(key=lambda x: x["score"], reverse=True)
#     for idx, r in enumerate(ranked_resumes, start=1):
#         r["rank"] = idx

#     return {
#         "job_title": job_title,
#         "resumes": ranked_resumes
#     }



# @router.post("/download-shortlist")
# async def download_shortlist(resume_files: List[str] = Form(...)):
#     zip_path = create_zip(resume_files, zip_name="shortlisted_resumes.zip")
#     # Cleanup original temp resumes
#     cleanup_files(resume_files)
#     return {"zip_file": zip_path}











from fastapi import APIRouter, UploadFile, File, Form
from typing import List
from ..services.recuiter.resume_parser import parse_resume
from ..services.recuiter.scoring import score_resume
from ..services.recuiterutils import save_uploaded_file, create_zip, cleanup_files

router = APIRouter(prefix="/resumes", tags=["Resumes"])

@router.post("/analyze")
async def analyze_resumes(
    job_title: str = Form(...),
    job_description: str = Form(...),
    resumes: List[UploadFile] = File(...)
):
    ranked_resumes = []
    temp_files = []

    for resume in resumes:
        # Save file temporarily
        path = save_uploaded_file(resume)
        temp_files.append(path)

        # Parse resume text and contact info
        text, contact_info = await parse_resume(resume)

        # Calculate score
        score_data = score_resume(text, job_description)

        # Detect red flags
        red_flags = []
        if "job hopping" in text.lower():
            red_flags.append("Job hopping")
        if "gap" in text.lower():
            red_flags.append("Employment gap")
        if not red_flags:
            red_flags.append("None")

        # Flatten data for frontend
        ranked_resumes.append({
            "file_name": resume.filename,
            "name": resume.filename.split('.')[0],
            "overall_score": score_data.get("overall_score", 0),
            "skills_matched": len(score_data["scoring_breakdown"]["skills"]["matched"]),
            "skills_total": score_data["scoring_breakdown"]["skills"]["max"],
            "experience": score_data["scoring_breakdown"]["experience"]["years_detected"],
            "red_flags": ", ".join(red_flags),
            "rank": 0
        })

    # Sort and assign ranks
    ranked_resumes.sort(key=lambda x: x["overall_score"], reverse=True)
    for idx, r in enumerate(ranked_resumes, start=1):
        r["rank"] = idx

    return {
        "job_title": job_title,
        "resumes": ranked_resumes
    }


@router.post("/download-shortlist")
async def download_shortlist(resume_files: List[str] = Form(...)):
    zip_path = create_zip(resume_files, zip_name="shortlisted_resumes.zip")
    cleanup_files(resume_files)
    return {"zip_file": zip_path}

# FastAPI entry

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.router import user  # adjust the import path based on your project
from app.router import analyze   # 👈 this is your resume.py file
from app.router import job, recuiter



app = FastAPI()


# CORS middleware (adjust origins as needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to your frontend domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
# app.include_router(user.router)
app.include_router(user.router)
app.include_router(analyze.router, prefix="/resume")
# Include routers
app.include_router(job.router)
app.include_router(recuiter.router)

@app.get("/")
async def root():
    return {"message": "Resume Analyzer API is running"}
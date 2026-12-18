from fastapi import FastAPI, APIRouter, Depends, UploadFile, File, HTTPException, Query
from fastapi.responses import StreamingResponse
from app.dependencies.auth import require_roles
from app.utils.constants import UserRole
import asyncio
from app.services.ai_service import analyze_resume,stream_ai_response,analyze_job, analyze_resume, generate_questions, fetch_external_data, generate_career_advice, stream_resume_analysis, extract_resume_text, generate_ai_response
from time import perf_counter
from app.schemas.ai import ChatRequest

router = APIRouter(
    prefix="/ai",
    tags=["AI"],
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.USER))]
)

@router.get("/")
async def analysis():
 start = perf_counter()
 resume, job, questions = await asyncio.gather(
    analyze_resume(),
    analyze_job(),
    generate_questions()
)
 end = perf_counter()
 execution_time = round(end - start, 2) 
 return {
    "status": 200,
    "message": "AI analysis completed",
    "data": {
        "resume_analysis": resume,
        "job_analysis":job,
        "interview_questions": questions,
        "execution_time": execution_time
    }
}

@router.get("/external-test")
async def external_test():
 start = perf_counter()
 user, post, todos = await fetch_external_data()
 end = perf_counter()
 execution_time = round(end - start, 2) 

 return {
    "status": 200,
    "message": "External data fetched successfully",
    "data": {
        "user": user,
        "posts": post,
        "todos": todos,
        "execution_time": execution_time
    }
}

@router.get("/career-advice")
async def career_advice():
    return StreamingResponse(
        generate_career_advice(),
        media_type="text/plain"
    )

@router.get("/resume-analysis/stream")
async def resume_analysis():
    return StreamingResponse(
        stream_resume_analysis(),
        media_type="text/event-stream"
    )

@router.post("/resume/upload")
def upload_resume(file: UploadFile = File(...)):
    filename, pages, text, wordCount = extract_resume_text(file)
    return  {
    "status": 200,
    "message": "Resume extracted successfully",
    "data": {
        "filename": filename,
        "total_pages": pages,
        "text": text,
        "word_count": wordCount
    }
}
@router.post("/chat",)
async def chat(prompt:ChatRequest,temp: float = None, max_tokens: int= None):
   response , model, input_token, output_token, total_token= await generate_ai_response(prompt.prompt,temp,max_tokens)
   return {
    "status": 200,
    "message": "AI response generated successfully",
    "data": {
        "response": response,
        "model": model,
        "usage": {
            "input_tokens": input_token ,
            "output_tokens": output_token,
            "total_tokens": total_token
        }
    }
}

@router.post("/chat/stream")
async def stream_chat(
    data: ChatRequest,
    temp: float = Query(default=0.3, ge=0, le=2),
    max_tokens: int = Query(default=1024, ge=1, le=2048)
):
    return StreamingResponse(
        stream_ai_response(data.prompt, temp, max_tokens),
        media_type="text/event-stream"
    )


@router.post("/ai-resume")
async def stream_chat(
    file: UploadFile = File(...),
    temp: float = Query(default=0.3, ge=0, le=2),
    max_tokens: int = Query(default=1024, ge=1, le=2048)
):
    response, fileName, usages, model = await analyze_resume(temp, max_tokens, file)
    return {
    "status": 200,
    "message": "Resume analyzed successfully",
    "data": {
        "filename": fileName,
        "analysis": response,
        "model": model,
        "usage": usages
    }
}


    



import asyncio
import httpx
import json
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from fastapi import HTTPException, UploadFile, Query
from google.genai import types
from google import genai
from app.config import GEMINI_API_KEY, GEMINI_MODEL
import json
import logging
from google.genai import types, errors
from app.prompts.resume import RESUME_ANALYSIS_PROMPT
from starlette.concurrency import run_in_threadpool
from app.schemas.ai import Candidate
from pydantic import ValidationError

client = genai.Client(api_key=GEMINI_API_KEY)


async def generate_ai_response(prompt: str,temp: float = Query(default=0.3, ge=0, le=2),max_tokens: int = Query(default=1024, ge=1, le=2048)):
   response = await client.aio.models.generate_content(
    model=GEMINI_MODEL,
    contents=prompt,
    config=types.GenerateContentConfig(
        temperature=temp,
        max_output_tokens=max_tokens
    )
)
   return response.text,response.model_version, response.usage_metadata.prompt_token_count ,response.usage_metadata.candidates_token_count ,response.usage_metadata.total_token_count



def format_sse(event: str, data: dict):
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"

logger = logging.getLogger(__name__)

async def stream_ai_response(
    prompt: str,
    temp: float = 0.3,
    max_tokens: int = 1024
):
    usage = None
    model = GEMINI_MODEL

    yield format_sse("start", {
        "status": "generating",
        "model": model
    })

    try:
        response = await client.aio.models.generate_content_stream(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=temp,
                max_output_tokens=max_tokens
            )
        )

        async for chunk in response:

            if chunk.usage_metadata is not None:
                usage = chunk.usage_metadata

            if chunk.model_version:
                model = chunk.model_version

            if chunk.text:
                yield format_sse("chunk", {
                    "text": chunk.text
                })

        yield format_sse("done", {
            "model": model,
            "usage": {
                "input_tokens": usage.prompt_token_count if usage else None,
                "output_tokens": usage.candidates_token_count if usage else None,
                "total_tokens": usage.total_token_count if usage else None
            }
        })

    except errors.APIError as e:

        error_messages = {
            400: "Invalid AI request.",
            401: "AI authentication failed.",
            403: "Access to the AI model denied.",
            404: "AI model not found.",
            429: "AI quota or rate limit exceeded.",
            500: "AI service temporarily unavailable.",
            503: "AI model is currently overloaded."
        }

        logger.warning("Gemini API error: %s", e.code)

        yield format_sse("error", {
            "code": e.code,
            "message": error_messages.get(
                e.code,
                "Something went wrong with the AI service."
            ),
            "retryable": e.code in [429, 500, 502, 503, 504]
        })

    except Exception as e:

        logger.error(
            "Unexpected streaming error: %s",
            type(e).__name__
        )

        yield format_sse("error", {
            "code": 500,
            "message": "An unexpected error occurred.",
            "retryable": False
        })
   



async def analyze_resume():
    await asyncio.sleep(3)
    return {
            "skills": ["React", "JavaScript", "Python"]
        }

async def analyze_job():
    await asyncio.sleep(4)
    return {
            "required_skills": ["Python", "FastAPI", "RAG"]
        }

async def generate_questions():
    await asyncio.sleep(5)
    return [
            "What is RAG?",
            "How does asynchronous programming work?"
        ]



async def fetch_user(client: httpx.AsyncClient):
    try:
        response = await client.get(
            "https://jsonplaceholder.typicode.com/users"
        )

        response.raise_for_status()

        return response.json()

    except httpx.HTTPStatusError as error:
        raise HTTPException(
            status_code=502,
            detail=f"External API returned an unsuccessful response",
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="External API request timed out"
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Unable to connect to external API"
        ) 

async def fetch_posts(client: httpx.AsyncClient):
    response = await client.get(
               "https://jsonplaceholder.typicode.com/posts?userId=1"
           )
    response.raise_for_status()
    return response.json()    

async def fetch_todos(client: httpx.AsyncClient):
    response = await client.get(
               "https://jsonplaceholder.typicode.com/todos?userId=1"
           )
    response.raise_for_status()
    return response.json()    

async def fetch_external_data():
    async with httpx.AsyncClient(timeout=10.0) as client:

        user, posts, todos = await asyncio.gather(
            fetch_user(client),
            fetch_posts(client),
            fetch_todos(client)
        )

        return user, posts, todos

async def generate_career_advice():   # Streaming Example
  dummy_advice = "Start by learning Python, basic data/math concepts, and how to call LLM APIs to build small, working projects—skip chasing every new framework until you can ship a reliable app. For most beginners, the fastest entry point is becoming an AI integrator (software engineers who wire models, retrieval, and guardrails into real products) rather than trying to train frontier models from scratch"
  advice = dummy_advice.split(" ")
  for i in advice:
        await asyncio.sleep(1)
        yield f"{i} "

async def stream_resume_analysis():
 events = [
    {
        "event": "start",
        "message": "Resume analysis started",
        "progress": 0
    },
    {
        "event": "progress",
        "message": "Extracting technical skills",
        "progress": 25
    }
    # Add the remaining events
    ]
 for event in events:
    data = {
    "message": event["message"],
    "progress": event["progress"]
}
    await asyncio.sleep(1)
    yield f"event: {event['event']}\ndata: {json.dumps(data)}\n\n"


MAX_FILE_SIZE = 5 * 1024 * 1024

def extract_resume_text(file: UploadFile):

    # Validate file type
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=415,
            detail="Unsupported file type. Only PDF files are allowed."
        )

    # Validate file size
    if file.size is not None and file.size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size cannot exceed 5 MB."
        )

    # Parse PDF and extract text
    try:
        res = PdfReader(file.file)

        text = "\n".join(
            page.extract_text() or "" for page in res.pages
        )

        total_pages = len(res.pages)

    except PdfReadError:
        raise HTTPException(
            status_code=400,
            detail="Invalid or corrupted PDF file."
        )

    # Validate extracted text
    if not text.strip():
        raise HTTPException(
            status_code=422,
            detail="No extractable text found in the PDF."
        )

    word_count = len(text.split())

    return file.filename, total_pages, text, word_count


async def analyze_resume(
    temp: float,
    max_tokens: int,
    file: UploadFile
):
    filename, pages, text, word_count = await run_in_threadpool(
        extract_resume_text,
        file
    )

    try:
        response = await client.aio.models.generate_content(
            model=GEMINI_MODEL,
            contents=text,
            config=types.GenerateContentConfig(
                system_instruction=RESUME_ANALYSIS_PROMPT,
                temperature=temp,
                max_output_tokens=max_tokens,
                response_mime_type="application/json",
                response_schema=Candidate
            )
        )

        result = Candidate.model_validate_json(response.text)

        usage = response.usage_metadata
        model = response.model_version or GEMINI_MODEL

        usages = {
            "input_tokens": usage.prompt_token_count if usage else None,
            "output_tokens": usage.candidates_token_count if usage else None,
            "total_tokens": usage.total_token_count if usage else None
        }

        return result.model_dump(), filename, usages, model

    except errors.APIError as e:

        if e.code == 503:
            raise HTTPException(
                status_code=503,
                detail="AI model is currently overloaded. Please try again later."
            )

        if e.code == 429:
            raise HTTPException(
                status_code=429,
                detail="AI rate limit or quota exceeded."
            )

        raise HTTPException(
            status_code=502,
            detail="Unable to generate AI response."
        )

    except ValidationError:
        raise HTTPException(
            status_code=502,
            detail="AI generated an invalid structured response."
        )


        

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()

API_KEY = os.getenv('GROQ_API_KEY') or os.getenv('s_key')
if not API_KEY:
    raise RuntimeError(
        'Missing Groq API key. Set GROQ_API_KEY or s_key in environment.'
    )

client = Groq(api_key=API_KEY)

origins = [
    'http://localhost:3000',
    'http://127.0.0.1:3000',
    'http://localhost:8501',
    'http://127.0.0.1:8501',
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

@app.get('/health')
def health():
    return {'status': 'ok'}

@app.post('/generate')
def generate_content(
    topic: str,
    technology: str,
    content_type: str,
    tone: str
):
    topic = topic.strip()
    technology = technology.strip()
    content_type = content_type.strip()
    tone = tone.strip()

    if not topic:
        raise HTTPException(status_code=422, detail='Topic is required.')

    prompt = f"Generate a {content_type}\n\nTopic: {topic}\nTechnology: {technology}\nTone: {tone}\n"

    try:
        response = client.chat.completions.create(
            model='llama-3.3-70b-versatile',
            messages=[
                {
                    'role': 'user',
                    'content': prompt
                }
            ]
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f'Content generation failed: {exc}'
        )

    try:
        content = response.choices[0].message.content
    except Exception:
        raise HTTPException(
            status_code=500,
            detail='Unexpected response format from Groq API.'
        )

    if not content:
        raise HTTPException(
            status_code=500,
            detail='Model returned empty content.'
        )

    return {'content': content}

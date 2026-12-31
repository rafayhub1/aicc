"""Campus assistant routes.

POST /api/chat answers a question from the handbook. POST /api/chat/transcribe
turns a short audio clip into text. Place ids are chosen from the handbook,
not by the language model.
"""

from typing import Literal

from fastapi import APIRouter, File, HTTPException, UploadFile, Request, Depends
from starlette.concurrency import run_in_threadpool
from app.access import client, limit, mobile
from pydantic import BaseModel, Field, field_validator

from app.groq_client import GroqError, transcribe_audio
from app.rag import reply

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatTurn(BaseModel):
    """One earlier message in the conversation."""
    role: Literal["user", "assistant"]
    content: str = Field(max_length=800)
    rule: str | None = Field(None, pattern=r"^[A-Z]{3}-[0-9]{2}$")


class ChatAsk(BaseModel):
    """The student's question plus a short history."""
    message: str = Field(min_length=1, max_length=1000)
    language: str = Field("auto", pattern=r"^(auto|roman|[a-z]{2,3}(-[A-Z]{2})?)$")
    generate: bool = False
    history: list[ChatTurn] = Field(default_factory=list, max_length=6)

    @field_validator("message")
    @classmethod
    def non_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Enter a handbook question.")
        return value.strip()


class Source(BaseModel):
    id: str
    question: str
    excerpt: str


class ChatAnswer(BaseModel):
    """Assistant text and any campus places the app should show as cards."""
    text: str
    sources: list[Source] = Field(default_factory=list)
    mode: str = "speech"
    language: str = "auto"
    place_ids: list[str] = Field(default_factory=list)


def groq_failure_status(error: GroqError) -> int:
    """Map an upstream Groq failure to 503 when the app should retry, otherwise 502."""
    if error.status in {401, 429, 503}:
        return 503
    return 502


@router.post("/transcribe", response_model=ChatAnswer)
async def transcribe_speech_to_text(file: UploadFile = File(...), user: dict = Depends(mobile)):
    """Turn an uploaded recording into text."""
    limit("speech", user["uid"], 6)
    limit("speech-global", "*", 24)
    try:
        audio = await file.read(8 * 1024 * 1024 + 1)
    finally:
        await file.close()
    if len(audio) < 800:
        raise HTTPException(status_code=400, detail="The recording was too short. Speak, then tap stop.")
    if len(audio) > 8 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="The recording is too long.")
    try:
        if audio[4:8] != b"ftyp":
            raise HTTPException(415, "Record a new M4A voice message.")
        text = await run_in_threadpool(transcribe_audio, "speech.m4a", audio, "audio/mp4")
    except GroqError as error:
        raise HTTPException(status_code=groq_failure_status(error), detail=error.message) from error
    return ChatAnswer(text=text)


@router.post("", response_model=ChatAnswer)
def answer_campus_question(body: ChatAsk, request: Request = None):
    """Answer a campus question and attach any matching place ids."""
    if request is not None:
        limit("questions", client(request), 90)
    if body.generate:
        user = mobile(request)
        limit("generation", user["uid"], 8)
        limit("generation-global", "*", 20)
    return ChatAnswer(**reply(body.message, [turn.model_dump() for turn in body.history],
                             body.language, body.generate))

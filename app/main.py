"""FastAPI entrypoint exposing /health, /chat, and /voice endpoints."""

import base64
from typing import Literal
import uuid

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import HumanMessage
from langgraph.types import Command
from pydantic import BaseModel

from app.graph import helpdesk_graph
from app.voice.stt import transcribe_audio
from app.voice.tts import synthesize_speech

app = FastAPI(title="HR/IT Helpdesk Agent", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    employee_id: str = "E101"
    role: Literal["employee", "hr", "it_admin"] = "employee"
    thread_id: str | None = None


class ConfirmTicketRequest(BaseModel):
    thread_id: str
    confirm: bool


def _run_graph(
    text: str,
    employee_id: str,
    role: Literal["employee", "hr", "it_admin"],
    input_channel: Literal["text", "voice"],
    thread_id: str | None = None,
) -> dict:
    tid = thread_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": tid}}
    result = helpdesk_graph.invoke(
        {
            "messages": [HumanMessage(content=text)],
            "employee_id": employee_id,
            "role": role,
            "input_channel": input_channel,
        },
        config=config,
    )

    state_snapshot = helpdesk_graph.get_state(config)
    interrupts = []
    for task in state_snapshot.tasks:
        if task.interrupts:
            interrupts.extend([intr.value for intr in task.interrupts])

    answer = ""
    if result.get("messages"):
        answer = str(result["messages"][-1].content)

    return {
        "thread_id": tid,
        "answer": answer,
        "guard_decision": result.get("guard_decision"),
        "sources": result.get("sources", []),
        "interrupts": interrupts,
    }


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/chat")
def chat(req: ChatRequest) -> dict:
    return _run_graph(
        text=req.message,
        employee_id=req.employee_id,
        role=req.role,
        input_channel="text",
        thread_id=req.thread_id,
    )


@app.post("/chat/confirm")
def confirm_ticket(req: ConfirmTicketRequest) -> dict:
    config = {"configurable": {"thread_id": req.thread_id}}
    result = helpdesk_graph.invoke(Command(resume={"confirm": req.confirm}), config=config)
    answer = str(result["messages"][-1].content) if result.get("messages") else ""
    return {
        "thread_id": req.thread_id,
        "answer": answer,
        "sources": result.get("sources", []),
    }


@app.post("/voice")
async def voice(
    audio: UploadFile = File(...),
    employee_id: str = Form("E101"),
    role: Literal["employee", "hr", "it_admin"] = Form("employee"),
    thread_id: str | None = Form(None),
    include_tts: bool = Form(True),
) -> dict:
    audio_bytes = await audio.read()
    transcript = transcribe_audio(audio_bytes, filename=audio.filename or "audio.webm")

    response = _run_graph(
        text=transcript,
        employee_id=employee_id,
        role=role,
        input_channel="voice",
        thread_id=thread_id,
    )
    response["transcript"] = transcript

    # TTS only ever receives the PII-redacted text returned by output_guard / refuse.
    if include_tts and response["answer"]:
        try:
            tts_bytes = synthesize_speech(response["answer"])
            response["audio_base64"] = base64.b64encode(tts_bytes).decode("ascii")
            response["audio_mime"] = "audio/mpeg"
        except Exception as exc:
            response["tts_error"] = str(exc)

    return response

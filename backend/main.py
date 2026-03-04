import uuid
import time
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import aiosqlite

from database import get_db, init_db
from models import Trace, TraceCreate, Analytics, CategoryStat, ChatRequest, ChatResponse
from llm import generate_chat_response, classify_trace
from seed import seed_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await seed_if_empty()
    yield


app = FastAPI(title="SupportLens API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "SupportLens"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Generate a chatbot response for the given user message."""
    start = time.time()
    try:
        response_text = await generate_chat_response(request.message)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"LLM error: {str(e)}")
    
    elapsed_ms = int((time.time() - start) * 1000)
    return ChatResponse(response=response_text, response_time_ms=elapsed_ms)


@app.post("/traces", response_model=Trace)
async def create_trace(trace_in: TraceCreate, db: aiosqlite.Connection = Depends(get_db)):
    """Receive a trace, classify it via LLM, and persist it."""
    try:
        category = await classify_trace(trace_in.user_message, trace_in.bot_response)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Classification error: {str(e)}")

    trace = Trace(
        id=str(uuid.uuid4()),
        user_message=trace_in.user_message,
        bot_response=trace_in.bot_response,
        category=category,
        timestamp=trace_in.timestamp or datetime.now(timezone.utc).isoformat(),
        response_time_ms=trace_in.response_time_ms,
    )

    await db.execute(
        """INSERT INTO traces (id, user_message, bot_response, category, timestamp, response_time_ms)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (trace.id, trace.user_message, trace.bot_response, trace.category, trace.timestamp, trace.response_time_ms),
    )
    await db.commit()
    return trace


@app.get("/traces", response_model=list[Trace])
async def list_traces(
    category: Optional[str] = Query(None, description="Filter by category"),
    db: aiosqlite.Connection = Depends(get_db),
):
    """Return all traces ordered by most recent first, with optional category filter."""
    if category:
        valid = {"Billing", "Refund", "Account Access", "Cancellation", "General Inquiry"}
        if category not in valid:
            raise HTTPException(status_code=400, detail=f"Invalid category. Must be one of: {', '.join(valid)}")
        cursor = await db.execute(
            "SELECT * FROM traces WHERE category = ? ORDER BY timestamp DESC", (category,)
        )
    else:
        cursor = await db.execute("SELECT * FROM traces ORDER BY timestamp DESC")
    
    rows = await cursor.fetchall()
    return [Trace(**dict(row)) for row in rows]


@app.get("/analytics", response_model=Analytics)
async def get_analytics(db: aiosqlite.Connection = Depends(get_db)):
    """Return aggregate stats: total traces, breakdown by category, avg response time."""
    cursor = await db.execute("SELECT COUNT(*) as total, AVG(response_time_ms) as avg_rt FROM traces")
    row = await cursor.fetchone()
    total = row["total"] or 0
    avg_rt = row["avg_rt"] or 0.0

    cursor = await db.execute(
        "SELECT category, COUNT(*) as cnt FROM traces GROUP BY category ORDER BY cnt DESC"
    )
    cat_rows = await cursor.fetchall()

    breakdown = [
        CategoryStat(
            category=r["category"],
            count=r["cnt"],
            percentage=round((r["cnt"] / total * 100), 1) if total > 0 else 0.0,
        )
        for r in cat_rows
    ]

    return Analytics(
        total_traces=total,
        category_breakdown=breakdown,
        avg_response_time_ms=round(avg_rt, 1),
    )

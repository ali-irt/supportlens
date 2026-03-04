# ─── SAMPLE PR ADDITION: GET /analytics/histogram ─────────────────────────
# This would be added to main.py in the feature/response-time-histogram branch

from pydantic import BaseModel

class HistogramBucket(BaseModel):
    bucket_label: str   # e.g. "0–500ms"
    min_ms: int
    max_ms: int
    count: int
    percentage: float

class HistogramResponse(BaseModel):
    buckets: list[HistogramBucket]
    total: int
    p50_ms: float
    p95_ms: float

BUCKETS = [
    ("0–500ms",   0,    500),
    ("500ms–1s",  500,  1000),
    ("1s–1.5s",   1000, 1500),
    ("1.5s–2s",   1500, 2000),
    ("2s+",       2000, 99999),
]

# @app.get("/analytics/histogram", response_model=HistogramResponse)
async def response_time_histogram(db: aiosqlite.Connection = Depends(get_db)):
    """Return response time distribution as histogram buckets with p50/p95."""
    cursor = await db.execute("SELECT response_time_ms FROM traces ORDER BY response_time_ms")
    rows = await cursor.fetchall()
    times = [r[0] for r in rows]
    total = len(times)
    
    if not total:
        return HistogramResponse(buckets=[], total=0, p50_ms=0, p95_ms=0)
    
    bucket_counts = {label: 0 for label, _, _ in BUCKETS}
    for t in times:
        for label, lo, hi in BUCKETS:
            if lo <= t < hi:
                bucket_counts[label] += 1
                break
    
    buckets = [
        HistogramBucket(
            bucket_label=label,
            min_ms=lo,
            max_ms=hi,
            count=bucket_counts[label],
            percentage=round(bucket_counts[label] / total * 100, 1),
        )
        for label, lo, hi in BUCKETS
    ]
    
    p50 = times[int(total * 0.50)]
    p95 = times[min(int(total * 0.95), total - 1)]
    
    return HistogramResponse(buckets=buckets, total=total, p50_ms=float(p50), p95_ms=float(p95))

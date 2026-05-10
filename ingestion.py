from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime
import asyncpg
import uvicorn

app = FastAPI(title="LitRPG Telemetry Catcher")

# Replace this with your actual Neon or Supabase URI
DATABASE_URL = "postgresql://postgres.xzekdoxzkipbopnosbsc:yGRm8FIntqUApFWd@aws-1-us-east-2.pooler.supabase.com:5432/postgres"

class ActivityLog(BaseModel):
    source: str
    application_name: str
    window_title: str
    url: str | None = None
    duration_seconds: int
    timestamp: datetime

@app.post("/api/track")
async def log_activity(data: ActivityLog):
    try:
        # Connect to your cloud database
        conn = await asyncpg.connect(DATABASE_URL)
        
        # Insert the data
        await conn.execute('''
            INSERT INTO activity_logs 
            (source, application_name, window_title, url, duration_seconds, log_timestamp)
            VALUES ($1, $2, $3, $4, $5, $6)
        ''', 
        data.source, data.application_name, data.window_title, 
        data.url, data.duration_seconds, data.timestamp)
        
        await conn.close()
        print(f"✅ Logged {data.duration_seconds}s of {data.application_name} to the cloud.")
        
        return {"status": "success", "recorded_app": data.application_name}
        
    except Exception as e:
        print(f"❌ Database error: {e}")
        raise HTTPException(status_code=500, detail="Database insertion failed")

if __name__ == "__main__":
    print("Starting Ingestion Server on http://localhost:8000 ...")
    uvicorn.run(app, host="127.0.0.1", port=8000)
from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

# Initialize the FastAPI app
app = FastAPI(title="Local Telemetry Agent")

# Define the exact structure we expect from the Chrome Extension
class BrowserTelemetry(BaseModel):
    url: str
    window_title: str
    timestamp: str
    source: str

# The endpoint that the Chrome extension POSTs to
@app.post("/api/log_url")
async def receive_browser_data(data: BrowserTelemetry):
    # For Phase 1, we just print it to the terminal.
    # Later, we will forward this to your PostgreSQL database.
    print("--- New Activity Logged ---")
    print(f"Time:  {data.timestamp}")
    print(f"Title: {data.window_title}")
    print(f"URL:   {data.url}")
    print("-" * 25)
    
    return {"status": "success", "message": "Data received"}

if __name__ == "__main__":
    # Run the server on localhost port 9999
    print("Starting local telemetry daemon on http://localhost:9999...")
    uvicorn.run(app, host="127.0.0.1", port=9999)
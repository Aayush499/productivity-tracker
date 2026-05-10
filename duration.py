import subprocess
import time
import requests
from datetime import datetime, timezone

def get_active_window_title():
    # ... (Insert the xprop subprocess logic we discussed earlier) ...
    pass

def track_durations():
    print("Starting duration tracker...")
    
    current_window = None
    start_time = None
    
    while True:
        new_window = get_active_window_title()
        
        # Hint 1: Check if the window has changed AND that it's not the very first run
        if new_window != current_window:
            if current_window is not None:
                # Calculate duration of the PREVIOUS window
                end_time = datetime.now(timezone.utc)
                duration_seconds = int((end_time - start_time).total_seconds())
                
                # Hint 2: Build your JSON payload matching the FastAPI schema
                payload = {
                    "source": "linux_daemon",
                    "application_name": current_window,
                    "window_title": current_window, # You can parse this further later
                    "url": None,
                    "duration_seconds": duration_seconds,
                    "timestamp": end_time.isoformat()
                }
                
                # TODO: Send a requests.post() to your FastAPI endpoint
                response = requests.post("http://127.0.0.1:8000/api/track", json=payload)
                print(f"Logged {duration_seconds}s on {current_window}")
            
            # Reset the state machine for the NEW window
            current_window = new_window
            start_time = datetime.now(timezone.utc)
            
        time.sleep(2) # Poll every 2 seconds for this MVP

if __name__ == "__main__":
    track_durations()
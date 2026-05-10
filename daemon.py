import subprocess
import time
import requests
from datetime import datetime, timezone

API_URL = "http://127.0.0.1:8000/api/track"

def get_active_window_name():
    try:
        # Ask the X11 display server for the active window ID
        root_prop = subprocess.check_output(['xprop', '-root', '_NET_ACTIVE_WINDOW'], stderr=subprocess.DEVNULL).decode('utf-8')
        window_id = root_prop.split()[-1]
        
        if window_id == '0x0':
            return "Desktop"

        # Ask X11 for the application class name of that specific window ID
        window_prop = subprocess.check_output(['xprop', '-id', window_id, 'WM_CLASS'], stderr=subprocess.DEVNULL).decode('utf-8')
        
        # WM_CLASS format is usually: WM_CLASS(STRING) = "window_name", "Application_Name"
        # We grab the second string for the clean application name
        app_name = window_prop.split('"')[3] 
        return app_name
    except Exception:
        return "Unknown"

def track_durations():
    print("🛡️ System Agent Online. Tracking active applications...")
    
    current_app = get_active_window_name()
    start_time = datetime.now(timezone.utc)
    
    while True:
        time.sleep(2) # Check every 2 seconds
        
        new_app = get_active_window_name()
        
        if new_app != current_app:
            end_time = datetime.now(timezone.utc)
            duration_seconds = int((end_time - start_time).total_seconds())
            
            # Only log if you spent more than 1 second on it (filters out rapid alt-tabbing)
            if duration_seconds > 1 and current_app != "Unknown":
                payload = {
                    "source": "linux_daemon",
                    "application_name": current_app,
                    "window_title": current_app, 
                    "url": None,
                    "duration_seconds": duration_seconds,
                    "timestamp": end_time.isoformat()
                }
                
                try:
                    # Fire to our FastAPI Catcher
                    requests.post(API_URL, json=payload)
                    print(f"📡 Sent: {duration_seconds}s on [{current_app}]")
                except requests.exceptions.ConnectionError:
                    print("⚠️ API unreachable. Is ingestion.py running?")
            
            # Reset state for the new application
            current_app = new_app
            start_time = datetime.now(timezone.utc)

if __name__ == "__main__":
    track_durations()
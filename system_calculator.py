import asyncio
import asyncpg
from datetime import datetime, timedelta, timezone

# Your IPv4 Supabase Connection String
DATABASE_URL = "postgresql://postgres.xzekdoxzkipbopnosbsc:eJM9d7LY70Cw04L4@aws-1-us-east-2.pooler.supabase.com:5432/postgres"

# The System Rules: Define what gives you stats and what drains them
STAT_CATEGORIES = {
    "Intelligence": {
        "apps": ["Code", "kitty", "gnome-terminal", "obsidian"],
        "urls": ["github.com", "stackoverflow.com", "leetcode.com", "docs.python.org"]
    },
    "Distraction": {
        "apps": ["steam", "discord"],
        "urls": ["youtube.com", "reddit.com", "twitter.com", "4chan.org"]
    }
}

async def calculate_daily_stats():
    print("🔮 System Engine computing daily stats...\n")
    
    # Connect to the database
    conn = await asyncpg.connect(DATABASE_URL)
    
    # SQL Query: Get the total time spent on every app/URL over the last 24 hours
    # We use SUM() to combine all the tiny fragments of time into one solid number
    query = """
        SELECT 
            source, 
            application_name, 
            url, 
            SUM(duration_seconds) as total_seconds 
        FROM activity_logs 
        WHERE log_timestamp >= NOW() - INTERVAL '24 hours'
        GROUP BY source, application_name, url;
    """
    
    records = await conn.fetch(query)
    await conn.close()

    # Initialize your daily RPG variables
    stats = {"Intelligence_XP": 0, "Distraction_Drain": 0, "Uncategorized_Time": 0}
    
    for row in records:
        source = row['source']
        app = row['application_name'].lower()
        url = row['url']
        duration = row['total_seconds']
        
        categorized = False
        
        # Check if it was a productive coding/learning session
        if (app in STAT_CATEGORIES["Intelligence"]["apps"]) or \
           (url and any(domain in url for domain in STAT_CATEGORIES["Intelligence"]["urls"])):
            stats["Intelligence_XP"] += duration
            categorized = True
            
        # Check if it was a distraction
        elif (app in STAT_CATEGORIES["Distraction"]["apps"]) or \
             (url and any(domain in url for domain in STAT_CATEGORIES["Distraction"]["urls"])):
            stats["Distraction_Drain"] += duration
            categorized = True
            
        if not categorized and app != "unknown":
            stats["Uncategorized_Time"] += duration

    # Format the output into human-readable minutes
    print("====== [ DAILY SYSTEM REPORT ] ======")
    print(f"🧠 Intelligence EXP Gained : {stats['Intelligence_XP'] // 60} minutes")
    print(f"⚠️ Focus Lost (Distraction): {stats['Distraction_Drain'] // 60} minutes")
    print(f"❓ Unmapped Time           : {stats['Uncategorized_Time'] // 60} minutes")
    print("=====================================")
    
    # Basic LitRPG Level Up Logic
    if stats['Intelligence_XP'] > (4 * 3600): # 4 hours of coding
        print("\n🏆 SYSTEM NOTIFICATION: [Deep Work] threshold reached. INT stat leveled up.")
    if stats['Distraction_Drain'] > (2 * 3600): # 2 hours of doomscrolling
        print("\n💀 SYSTEM WARNING: [Fatigue] status effect applied. Focus penalized.")

if __name__ == "__main__":
    asyncio.run(calculate_daily_stats())
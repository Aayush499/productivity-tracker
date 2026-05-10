import urllib.parse
from sqlalchemy import create_engine

# 1. Put your NEW, simple password here (No brackets, no quotes inside the string)
# my_password = 

# 2. Safely encode it (This prevents any URL parsing errors)
encoded_password = urllib.parse.quote_plus(my_password)

# 3. Build the Supabase URL
# Using the pooler address and your project reference
url = f"postgresql://postgres.kbbrbpykcqgsiulwwclw:{encoded_password}@aws-1-us-west-2.pooler.supabase.com:5432/postgres"

print("Attempting to connect to Supabase...")

try:
    engine = create_engine(url)
    with engine.connect() as conn:
        print("🟢 Connection Successful! The password is correct and the database is ready.")
except Exception as e:
    print(f"🔴 Connection Failed:\n{e}")
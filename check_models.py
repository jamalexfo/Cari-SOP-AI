import toml
from google import genai
import sys

# Avoid unicode errors in Windows console
def safe_print(msg):
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode('ascii', 'replace').decode('ascii'))

try:
    secrets = toml.load(".streamlit/secrets.toml")
    api_key = secrets["gemini"]["GOOGLE_API_KEY"]
except Exception as e:
    safe_print(f"Error loading secrets: {e}")
    exit(1)

client = genai.Client(api_key=api_key)

safe_print("Listing available models via client.models.list()...")

try:
    count = 0
    # Iterate over models. Note: proper method depends on specific SDK version associated with 'google-genai'
    # but client.models.list() is standard in the v1 SDK.
    for model in client.models.list():
        name = model.name
        safe_print(f"Found model: {name}")
        
        if "embed" in name.lower():
            safe_print(f"  [TESTING] {name}...")
            try:
                client.models.embed_content(
                    model=name,
                    contents="Test content"
                )
                safe_print(f"  [PASSED] {name} works!")
            except Exception as e:
                safe_print(f"  [FAILED] {name}: {e}")
        count += 1
        
    if count == 0:
        safe_print("No models returned by list().")

except Exception as e:
    safe_print(f"Error: {e}")


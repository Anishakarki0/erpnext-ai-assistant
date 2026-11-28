import os
from openai import OpenAI

print("ERPNext AI Assistant")
print("--------------------")

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    print("API key not configured yet.")
    print("AI connection test skipped.")
else:
    client = OpenAI(api_key=api_key)
    print("OpenAI client initialized successfully.")
    print("No API request has been sent.")

import os, socket, urllib.request
from dotenv import load_dotenv

load_dotenv()
host = "generativelanguage.googleapis.com"

print("Proxies Python sees:", urllib.request.getproxies())

try:
    print("getaddrinfo OK:", socket.getaddrinfo(host, 443)[0][4])
except Exception as e:
    print("getaddrinfo FAILED:", e)

from google import genai
try:
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    names = [m.name for m in client.models.list()]
    print("Gemini call OK, first models:", names[:5])
except Exception as e:
    print("Gemini call FAILED:", repr(e))
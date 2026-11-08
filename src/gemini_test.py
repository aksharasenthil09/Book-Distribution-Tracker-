from google import genai
from gemini_config import GEMINI_API_KEY, GEMINI_MODEL

if not GEMINI_API_KEY:
    raise SystemExit("Set GEMINI_API_KEY in your local .env first.")

client = genai.Client(api_key=GEMINI_API_KEY)

response = client.models.generate_content(
    model=GEMINI_MODEL,
    contents="Explain what a school book distribution tracker does in one sentence."
)

print(response.text)

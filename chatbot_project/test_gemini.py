
from google import genai

client = genai.Client()

response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents="Explain what an API is in two simple sentences."
)

print(response.text)

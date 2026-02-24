import os
from dotenv import load_dotenv
from google import genai

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError("api key cannot found")
    MODEL = "gemini-2.5-flash"
    CONTENTS = "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=MODEL, contents=CONTENTS
    )
    if response.usage_metadata == None:
        raise RuntimeError("Fail to get response, please try again.")
    else:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        print(f"Response:\n{response.text}")

if __name__ == "__main__":
    main()

import os
import argparse
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import system_prompt
from config import MAX_ITERS
from functions.call_function import available_functions, call_function


def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError("api key cannot found")
    MODEL = "gemini-2.5-flash"
    CONTENTS = "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."

    #read args
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    client = genai.Client(api_key=api_key)
    for _ in range(MAX_ITERS):
        response = client.models.generate_content(
            model=MODEL,
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0,
                tools=[available_functions]
                ),
        )
        if response.usage_metadata == None:
            raise RuntimeError("Fail to get response, please try again.")
        
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        
        if response.candidates and len(response.candidates) != 0:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if response.function_calls != None:
            function_results = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call)
                if len(function_call_result.parts) == 0:
                    raise Exception("parts should not be empty")
                
                function_response_object = function_call_result.parts[0].function_response
                if function_response_object == None:
                    raise Exception("Function response object should not be none")
                if function_response_object.response == None:
                    raise Exception("Response should not be none")
                function_results.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
                # print(f"Calling function: {function_call.name}({function_call.args})")
            messages.append(types.Content(role="user", parts=function_results))
        else:
            print(f"Final Response:\n{response.text}")
            return
    print("Reach the maximum number of iterations")
    sys.exit(1)

if __name__ == "__main__":
    main()

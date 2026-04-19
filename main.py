import argparse
import os, sys

from call_function import available_functions, call_function
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt

def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY Not Set")

    client = genai.Client(api_key=api_key)

    # End of genai setup

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
                temperature=0
            )
        )
        candidates = response.candidates
        for candidate in candidates:
            messages.append(candidate.content)


        usage = response.usage_metadata
        if not usage:
            raise RuntimeError("Failed API Request")
        
        if args.verbose:
            print("User prompt:", args.user_prompt)
            print("Prompt tokens:", usage.prompt_token_count)
            print("Response tokens:", usage.candidates_token_count)

        function_results = []
        if response.function_calls:
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, args.verbose)
                if len(function_call_result.parts) == 0:
                    raise Exception("parts list is empty")
                if not function_call_result.parts[0].function_response:
                    raise Exception("function_response is None")
                if not function_call_result.parts[0].function_response.response:
                    raise Exception("The actual response of the function is None")
                function_results.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
                
            messages.append(types.Content(role="user", parts=function_results))
        else:
            print("Response:")
            print(response.text)
            return
        
    print("Agent reached the maximum number of iterations (20) without producing a final response.")
    sys.exit(1)

if __name__ == "__main__":
    main()
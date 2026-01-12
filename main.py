import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai import errors
from prompts import system_prompt
from call_function import available_functions, call_function

def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("Helpful message about missing GEMINI_API_KEY")

    client = genai.Client(api_key=api_key)

    for _ in range(20):
        try: 
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],system_instruction=system_prompt, temperature=0
                ),
            )
        except errors.ClientError as e:
            print("Error calling Gemini API:", e)
            return 

        for candidate in response.candidates:
            messages.append(candidate.content)
            

        usage = response.usage_metadata

        if usage is None:
            raise RuntimeError("no response")
        elif args.verbose is True:
            print(f'User prompt: {args.user_prompt}')
            print(f'Prompt tokens: {usage.prompt_token_count}')
            print(f'Response tokens: {usage.candidates_token_count}')

        if not response.function_calls:
            print("Response:")
            print(response.text)
            return 

        function_responses = []
        for function_call in response.function_calls:
            result = call_function(function_call, args.verbose)

            if not result.parts or not result.parts[0].function_response:
                raise RuntimeError(f"Empty function response for {function_call.name}")

            tool_response = result.parts[0].function_response.response
            if tool_response is None or "result" not in tool_response:
                raise RuntimeError(f"Empty function response for {function_call.name}")

            if args.verbose:
                print(f"-> {tool_response['result']}")

            function_responses.append(result.parts[0])
        
        if function_responses:
            messages.append(
                types.Content(
                    role="user",
                    parts=function_responses,
                ) 
            )
    
    print("Agent reached maximum iterations without producing a final response.")

if __name__ == "__main__":
    main()

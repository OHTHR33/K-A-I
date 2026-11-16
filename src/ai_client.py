import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

def create_client():
    # get the .env path
    env_path = Path(__file__).resolve().parent.parent / ".env"

    # load api key
    load_dotenv(dotenv_path=env_path, override=True)
    api_key = os.getenv("OPENAI_API_KEY")

    # check for key
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not set in the .env file.")

    # create client
    return OpenAI(api_key=api_key)

def generate_answers(client, question):

    # check question before sending 
    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty")

    if len(question) > 500:
        raise ValueError("Question is too long")

    # request 5 possible answers
    response = client.responses.create(
        model="gpt-4o-mini",
        instructions=(
            "You are a trivia assistant"
            "Give 5 short, factually correct answers to the question"
            "Prefer less obvious answers where possible"
            "Return a numbered list only"
            "Do not invent or make up your own answers"
        ),
        input=question,
        max_output_tokens=150,
        store=False
    )

    return response.output_text



if __name__ == "__main__":
    client = create_client().with_options(
        max_retries=0,
        timeout=20.0
    )

    question = "Name a part of the human hand"

    print(f"Question: {question}")

    # confirmation before making a paid request - prevent from being £1bn in debt
    confirm = input("Send 1 API request? (y/n): ")

    if confirm.lower() == "y":
        answers = generate_answers(client, question)
        print(f"\nAI answers:\n{answers}")
    else:
        print("Request cancelled")


import os
import json
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from src.usage_tracker import UsageTracker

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

def validate_answers(data):
    # check if data is a dictionary
    if not isinstance(data, dict):
        return[]

    answers = data.get("answers")

    # check that answers is a list
    if not isinstance(answers, list):
        return[]

    valid_answers = []
    seen = set()

    for answer in answers:
        # skip any value that is not text
        if not isinstance(answer, str):
            continue

        answer = answer.strip()

        # skip empty
        if not answer:
            continue

        # skip dupes
        if answer.lower() in seen:
            continue

        seen.add(answer.lower())
        valid_answers.append(answer)

    return valid_answers[:5]

def get_cached_answers(question, cache):
    # clean question before checking the cache -- normalisation
    question_key = " ".join(question.lower().split())

    # check for saved question
    return cache.get(question_key)


def generate_answers(client, question, cache, tracker):
    question = question.strip()

    # check question
    if not question:
        raise ValueError("Question cannot be empty")

    if len(question) > 500:
        raise ValueError("Question is too long")

    # check cache first
    cached = get_cached_answers(question, cache)

    if cached is not None:
            return cached.copy()

    # check api request limit
    if not tracker.can_request():
        raise RuntimeError("API request limit reached")


    # get 5 possible answers
    response = client.responses.create(
        model="gpt-4o-mini",
        
        instructions=(
            "You are an expert trivia assistant for Krillion. "
            "The game rewards uncommon but valid answers. "
            "Your goal is to suggest 5 rare, obscure, factually correct answers. "
            "Prioritise answers that most players would not think of. "
            "Avoid obvious, mainstream or commonly known answers. "
            "Explore lesser-known historical, regional, cultural and specialist examples. "
            "Every answer must match the question exactly. "
            "Use specific, recognised names rather than invented terms. "
            "Do not sacrifice factual accuracy for obscurity. "
            "Keep each answer as short as possible. "
            "Return answers that would be considered a One in a Krillion answer. "
            "Return exactly 5 distinct answers as a valid JSON object. "
            'Use this format: {"answers": ["answer1", "answer2", '
            '"answer3", "answer4", "answer5"]}. '
            "Return JSON only, with no explanations."
        ),

        input=f"Return your answer as JSON for this question: {question}",
        text={"format": {"type": "json_object"}},
        max_output_tokens=200,
        store=False
    )
    tracker.record_request(response)

    # convert json into python data
    try:
        data = json.loads(response.output_text)
    except (json.JSONDecodeError, TypeError):
        return []

    answers = validate_answers(data)

    # save valid answers
    if answers:
        question_key = " ".join(question.lower().split())
        cache[question_key] = answers.copy()

    return answers




if __name__ == "__main__":
    client = create_client().with_options(
        max_retries=0,
        timeout=20.0
    )

    question = "Name a chemical element"

    print(f"Question: {question}")

    # confirmation before making a paid request - prevent from being £1bn in debt
    confirm = input("Send 1 API request? (y/n): ")

    if confirm.lower() == "y":
        answer_cache = {}
        tracker = UsageTracker(max_requests=20)
        answers = generate_answers(client, question, answer_cache, tracker)

        print("\nAI answers:")

        for i, answer in enumerate(answers, start=1):
            print(f"{i}. {answer}")

        print(f"\nReturned data type: {type(answers)}")
    else:
        print("Request cancelled")


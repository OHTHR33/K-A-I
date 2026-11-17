
from src.ai_client import create_client
from src.pipeline import process_question
from src.usage_tracker import UsageTracker


def main():
    # create client and tracker
    client = create_client().with_options(
        max_retries=0,
        timeout=20.0
    )

    cache = {}
    tracker = UsageTracker(max_requests=20)

    # ask before processing
    confirm = input("Capture screen and send API request if needed? (y/n): ")

    if confirm.lower() != "y":
        print("Cancelled")
        return

    # process question
    question, answers = process_question(
        client,
        cache,
        tracker
    )

    if not question:
        print("No question detected")
        return

    print(f"\nQuestion: {question}")

    if not answers:
        print("No answers generated")
        return

    print("\nSuggested answers:")

    for i, answer in enumerate(answers, start=1):
        print(f"{i}. {answer}")

    print(f"\nUsage: {tracker.get_summary()}")


if __name__ == "__main__":
    main()

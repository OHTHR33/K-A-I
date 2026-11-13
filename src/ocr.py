
from PIL import Image
import pytesseract


def preprocess_image(image):
    # Convert an image to grayscale and resize it by 2x
    gray_image = image.convert("L")

    resized_image = gray_image.resize(
        (gray_image.width * 2, gray_image.height * 2),
        Image.Resampling.LANCZOS
    )

    return resized_image


def extract_text(image_path):
    # Extract all text from an image
    with Image.open(image_path) as image:
        processed_image = preprocess_image(image)
        text = pytesseract.image_to_string(processed_image)

    return " ".join(text.split())


def group_ocr_blocks(data):
    # Group recognised OCR words by their block number
    blocks = {}

    for i, block_num in enumerate(data["block_num"]):
        word = data["text"][i]

        if not word.strip():
            continue

        if block_num not in blocks:
            blocks[block_num] = []

        blocks[block_num].append({
            "text": word,
            "top": data["top"][i],
            "height": data["height"][i],
            "line": data["line_num"][i],
            "confidence": data["conf"][i]
        })

    return blocks


def calculate_average_height(words):
    # Calculate the average height of recognised words
    if not words:
        return 0

    total_height = sum(word["height"] for word in words)

    return total_height / len(words)


def identify_question_block(blocks):
    # Identify the block with the largest average word height
    highest_average = 0
    question_block = None

    for block_num, words in blocks.items():
        average_height = calculate_average_height(words)

        if average_height > highest_average:
            highest_average = average_height
            question_block = block_num

    return question_block


def extract_question(image_path):
    # Extract the most likely question from an image
    with Image.open(image_path) as image:
        data = pytesseract.image_to_data(
            image,
            output_type=pytesseract.Output.DICT
        )

    blocks = group_ocr_blocks(data)
    question_block = identify_question_block(blocks)

    if question_block is None:
        return None

    question_words = [
        word["text"]
        for word in blocks[question_block]
    ]

    return " ".join(question_words)


def inspect_ocr_data(image_path):
    # Print detailed OCR information for debugging
    with Image.open(image_path) as image:
        data = pytesseract.image_to_data(
            image,
            output_type=pytesseract.Output.DICT
        )

    for i, word in enumerate(data["text"]):
        if not word.strip():
            continue

        print(
            f"Word: {word}, "
            f"Top: {data['top'][i]}, "
            f"Height: {data['height'][i]}, "
            f"Block: {data['block_num'][i]}, "
            f"Paragraph: {data['par_num'][i]}, "
            f"Line: {data['line_num'][i]}, "
            f"Confidence: {data['conf'][i]}"
        )


def main():
    # Test question extraction against saved screenshots
    filenames = [
        "captures/small.png",
        "captures/medium.png",
        "captures/large.png"
    ]

    for filename in filenames:
        question = extract_question(filename)

        print(f"\n--- {filename} ---")
        print(f"Extracted question: {question}")


if __name__ == "__main__":
    main()

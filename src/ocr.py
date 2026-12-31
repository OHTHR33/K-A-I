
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

def is_prompt_header(words):
    # check if a text block is the games prompt heading
    text = " ".join(word["text"] for word in words)
    return text.upper().startswith("PROMPT")

def is_footer(words):
    text = " ".join(word["text"] for word in words).lower()
    return "rarer" in text and "deeper" in text





def identify_question_block(blocks):
    question_blocks = []
    header_bottom = None
    footer_top = None

    # find header and footer positions
    for words in blocks.values():
        if is_prompt_header(words):
            bottom = max(
                word["top"] + word["height"] for word in words
            )

            # keep earliest header
            if header_bottom is None or bottom < header_bottom:
                header_bottom = bottom

        if is_footer(words):
            top = min(word["top"] for word in words)

            # keep earliest footer
            if footer_top is None or top < footer_top:
                footer_top = top

    # no header found, dont guess the question
    if header_bottom is None:
        return []

    for block_num, words in blocks.items():

        # skip header and footer
        if is_prompt_header(words) or is_footer(words):
            continue

        avg_height = calculate_average_height(words)
        block_top = min(word["top"] for word in words)
        block_bottom = max(
            word["top"] + word["height"] for word in words
        )

        # skip anything above the header
        if block_top < header_bottom:
            continue

        # skip anything below the footer
        if footer_top is not None and block_bottom > footer_top:
            continue

        # keep blocks with larger text
        if avg_height >= 15:
            question_blocks.append(block_num)

    return question_blocks



def extract_question_psm6(image):
    # read image as one block of text
    text = pytesseract.image_to_string(
        image,
        config="--psm 6"
    )

    lines = text.splitlines()
    question_lines = []
    found_question = False

    for line in lines:
        line = line.strip()

        # skip empty lines
        if not line:
            continue

        lower_line = line.lower()

        # skip prompt header
        if lower_line.startswith("prompt"):
            continue

        # stop at footer
        if "rarer" in lower_line and "deeper" in lower_line:
            break

        # find start of question
        if not found_question:
            if not lower_line.startswith("name "):
                continue

            found_question = True

        question_lines.append(line)

    # join question lines
    question = " ".join(" ".join(question_lines).split())

    # reject incomplete questions
    if len(question.split()) < 3:
        return None

    return question




def extract_question(image_path):
    with Image.open(image_path) as image:

        # try original image first
        data = pytesseract.image_to_data(
            image,
            output_type=pytesseract.Output.DICT
        )

        blocks = group_ocr_blocks(data)
        question_blocks = identify_question_block(blocks)

        # retry with preprocessing if needed
        if not question_blocks:
            processed_image = preprocess_image(image)

            data = pytesseract.image_to_data(
                processed_image,
                output_type=pytesseract.Output.DICT
            )

            blocks = group_ocr_blocks(data)
            question_blocks = identify_question_block(blocks)

        # last attempt using psm 6
        if not question_blocks:
            return extract_question_psm6(image)

    question_words = []

    # combine selected blocks
    for block_num in question_blocks:
        for word in blocks[block_num]:
            question_words.append(word["text"])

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

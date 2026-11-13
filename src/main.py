from capture import capture_region
from ocr import extract_text

def main():
    print("Krillion AI Assistant starting...")

    question_area = (915, 345, 700, 150) 
    capture_region(*question_area, output_path="region.png")
    result = extract_text("region.png")
    print(result)


if __name__ == "__main__":
    main()
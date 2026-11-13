import mss
from pathlib import Path

def capture_screen(output_path="screenshot.png", region=None):
    with mss.MSS() as sct:

        # capture the main monitor if no region is given
        if region is None:
            region = sct.monitors[1]


        # capture the selected region
        screenshot = sct.grab(region)

        # save ss
        mss.tools.to_png(screenshot.rgb, screenshot.size, output=output_path)

        print(f"Screenshot saved as {Path(output_path).resolve()}")


def capture_region(left, top, width, height, output_path="region.png"):

    region = {
        "left": left,
        "top": top,
        "width": width, 
        "height": height
    }

    
    # validate region values and reject invalid ones
    for name, value in region.items():
        if type(value) is not int:
            raise TypeError(f"{name} must be an integer")
    if width <= 0:
        raise ValueError("Width must be greater than 0.")
    if height <= 0:
        raise ValueError("Height must be greater than 0.")          
         
        
    capture_screen(output_path=output_path, region=region)  

if __name__ == "__main__":
    capture_screen()
    capture_region(200, 150, 800, 200) # top value adjusted from 100 -> 150 to avoid unwanted text







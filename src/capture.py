import mss

def capture_screen(output_path="screenshot.png"):
    with mss.MSS() as sct:
        # screenshot 
        screenshot = sct.grab(sct.monitors[1])

        # save screenshot to the specified path
        mss.tools.to_png(screenshot.rgb, screenshot.size, output=output_path)

        print(f"Screenshot saved as {output_path}")



def capture_region(left, top, width, height, output_path="region.png"):
    with mss.MSS() as sct:
        region = {
            "left": left,
            "top": top,
            "width": width,
            "height": height,
        }

        screenshot = sct.grab(region)

        mss.tools.to_png(screenshot.rgb, screenshot.size, output=output_path)

        print(f"Screenshot saved as {output_path}")

if __name__ == "__main__":
    # capture_screen()
    capture_region(200, 100, 800, 200, output_path="region.png")
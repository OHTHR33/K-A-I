import mss

def capture_screen():
    with mss.MSS() as sct:
        # screenshot 
        screenshot = sct.grab(sct.monitors[1])

        # save screenshot to the current directory
        mss.tools.to_png(screenshot.rgb, screenshot.size, output="screenshot.png")

        print("Screenshot saved as screenshot.png")

if name__ == "__main__":
    capture_screen()

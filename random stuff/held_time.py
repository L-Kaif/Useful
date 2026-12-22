import ctypes
import time

user32 = ctypes.windll.user32

VK_LBUTTON = 0x01

holding = False
press_time = 0
release_time = 0

print("Mouse click delay tracker running...")
print("Press CTRL+C to stop.\n")

try:
    while True:
        pressed = bool(user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000)

        if pressed and not holding:
            press_time = time.perf_counter()

            if release_time:
                delay = press_time - release_time
                print(f"Delay between clicks: {delay:.4f}s")

            holding = True

        elif not pressed and holding:
            release_time = time.perf_counter()

            hold_duration = release_time - press_time
            print(f"Hold duration: {hold_duration:.4f}s")

            holding = False

        time.sleep(0.001)

except KeyboardInterrupt:
    print("\nTracker stopped.")


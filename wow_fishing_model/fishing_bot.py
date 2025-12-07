import pyautogui, time, os
import numpy as np
import soundcard as sc
from pynput import keyboard
import cv2

# Global variable to track if ESC is pressed
esc_pressed = False

def on_press(key):
    """Keyboard listener callback for key press events"""
    global esc_pressed
    if key == keyboard.Key.esc:
        esc_pressed = True

def on_release(key):
    """Keyboard listener callback for key release events"""
    global esc_pressed
    if key == keyboard.Key.esc:
        esc_pressed = False

# Function to simulate casting a fishing line
def cast_line(castingkey):
    # Sleep for a random time between 0.3 and 0.55 seconds
    time.sleep(np.random.uniform(0.4,0.8))
    # Press down the casting key
    pyautogui.keyDown(f'{castingkey}')
    # Sleep for a random time between 0.1 and 0.5 seconds
    time.sleep(np.random.uniform(0.1,0.4))
    # Release the casting key
    pyautogui.keyUp(f'{castingkey}')

# Function to find the bobber in the game
def find_bob():
    bob_found = False
    # Get the current working directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # Define the directory where the bobber images are stored
    bob_directory = os.path.join(os.path.dirname(current_dir), "img")

    # Debug: show path and number of templates
    bob_files = [f for f in os.listdir(bob_directory) if f.endswith((".jpg", ".png"))]
    print(f"<< Looking for Bob using {len(bob_files)} templates from {bob_directory} >>")
    print(f"<< Templates: {', '.join(bob_files)} >>")
    print("<< Hold esc to quit. >>")
    # Sleep for a random time between 1.3 and 1.7 seconds
    time.sleep(np.random.uniform(1.3,1.7))

    # If the escape key is pressed, exit the program
    if esc_pressed:
        print("<< Exiting >>")
        exit()

    try:
        import subprocess
        import tempfile

        # Use spectacle for screenshots (native KDE Wayland support)
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
            tmp_path = tmp.name

        try:
            # spectacle -b (background) -m (current monitor) -o (output file)
            subprocess.run(['spectacle', '-b', '-m', '-o', tmp_path],
                          check=True, capture_output=True, timeout=15)
            screen_img = cv2.imread(tmp_path)
            if screen_img is None:
                print(f"<< Failed to read screenshot >>")
                os.unlink(tmp_path)
                return False
            screen_gray = cv2.cvtColor(screen_img, cv2.COLOR_BGR2GRAY)
            os.unlink(tmp_path)
        except subprocess.TimeoutExpired:
            print(f"<< Screenshot timeout >>")
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            return False
        except FileNotFoundError:
            print(f"<< spectacle not found. Install with: sudo apt install spectacle >>")
            return False
        except Exception as e:
            print(f"<< Screenshot failed: {e} >>")
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            return False

        # Crop to center region only (75% width x 75% height = 56% of total area)
        # This speeds up matching and reduces false positives from screen edges
        screen_height, screen_width = screen_gray.shape
        center_x = screen_width // 2
        center_y = screen_height // 2

        # Define search region: 3/8 left, 3/8 right, 3/8 up, 3/8 down from center
        # This covers most bobber positions while still scanning ~half the screen
        x1 = center_x - (screen_width * 3) // 8
        x2 = center_x + (screen_width * 3) // 8
        y1 = center_y - (screen_height * 3) // 8
        y2 = center_y + (screen_height * 3) // 8

        # Crop to center region
        screen_gray_cropped = screen_gray[y1:y2, x1:x2]

        # Apply bilateral filter for better matching (reduces noise while preserving edges)
        screen_gray_filtered = cv2.bilateralFilter(screen_gray_cropped, 9, 75, 75)

        best_match = None
        best_confidence = 0

        # Loop through all the files in the bobber directory
        for file in os.listdir(bob_directory):
            # If the file is a jpg or png image
            if file.endswith((".jpg", ".png")):
                file_path = f"{bob_directory}/{file}"
                # Load the template image
                template = cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)
                if template is None:
                    continue

                # Apply bilateral filter to template as well
                template_filtered = cv2.bilateralFilter(template, 9, 75, 75)

                # Perform template matching using TM_CCOEFF_NORMED (more selective than TM_CCORR_NORMED)
                # Using single scale (1.0) to avoid false positives from multi-scale matching
                result = cv2.matchTemplate(screen_gray_filtered, template_filtered, cv2.TM_CCOEFF_NORMED)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

                # Track best match across all templates
                if max_val > best_confidence:
                    h, w = template_filtered.shape
                    best_confidence = max_val
                    best_match = {
                        'location': max_loc,
                        'size': (w, h),
                        'template': file
                    }

        # If confidence is high enough (0.8 threshold)
        if best_match and best_confidence >= 0.8:
            print(f"<< Bob identified! (template: {best_match['template']}, "
                  f"confidence: {best_confidence:.2f}) >>")
            # Get match dimensions
            w, h = best_match['size']
            max_loc = best_match['location']

            # Adjust coordinates back to full screen (since we cropped to center region)
            adjusted_x = max_loc[0] + x1
            adjusted_y = max_loc[1] + y1

            # Calculate center position with random offset
            center_x = adjusted_x + w // 2 + np.random.uniform(-3, 3)
            center_y = adjusted_y + h // 2 + np.random.uniform(-3, 3)
            print("<< Moving to bob... >>")
            # Move the mouse to the calculated location
            pyautogui.moveTo(center_x, center_y, np.random.uniform(0.4, 1.1), pyautogui.easeOutQuad)
            bob_found = True
    except Exception as e:
        print(f"<< Error finding bob: {e} >>")
        pass

    return bob_found

# Function to list all available audio output devices
def list_audio_devices():
    """List all available audio output devices"""
    try:
        speakers = sc.all_speakers()
        return speakers
    except Exception as e:
        print(f"<< Error listing audio devices: {e} >>")
        return []

# Function to simulate reeling in the fishing line
def reel_in(audio_source_name):
    seconds_timer = 0
    reeled = False

    while True:
        # If the escape key is pressed, exit the program
        if esc_pressed:
            print("<< Exiting >>")
            exit()

        # Get the microphone that corresponds to the selected audio output device
        mic = sc.get_microphone(id=audio_source_name, include_loopback=True)
        # Record audio from the microphone
        data = mic.record(samplerate=48000, numframes=48000)
        # Calculate the peak of the audio signal
        audio_peak = np.max(abs(data))
        seconds_timer += 1

        # If the audio peak is greater than 0.06
        if audio_peak > 0.01:
            print(f"<< Sound detected! (peak: {audio_peak:.3f}, threshold: 0.01) >>")
            print("<< You (hopefully) caught something! >>")
            # Simulate a right mouse button click
            print("<< Clicking right mouse button... >>")
            pyautogui.mouseDown(button='right')
            time.sleep(np.random.uniform(0.03,0.08))
            pyautogui.mouseUp(button='right')
            print("<< Click completed! >>\n")
            time.sleep(np.random.uniform(0.35,0.5))
            reeled = True
            break

        # If the timer has exceeded 12 seconds
        if seconds_timer > 12:
            print("<< Failed. Trying again. >>")
            break

    return reeled

# Main function
def main():
    print("Welcome to BaitMaster 1.0. Enjoy fishing.")
    print("\n" + "=" * 60)
    print("AUDIO OUTPUT DEVICE SELECTION")
    print("=" * 60)

    # List all audio output devices
    speakers = list_audio_devices()

    if not speakers:
        print("\n<< No audio devices found! >>")
        print("<< Using default speaker... >>")
        selected_audio_source = sc.default_speaker().name
    else:
        print(f"\n<< Found {len(speakers)} audio output device(s) >>")
        print("\nSelect the audio device that WoW uses:")

        # Show all available speakers
        for i, speaker in enumerate(speakers, start=1):
            print(f"[{i}] {speaker.name}")
        print(f"[{len(speakers)+1}] Exit")

        while True:
            try:
                choice = input("\nYour choice >> ")

                if choice == str(len(speakers)+1):
                    exit()

                idx = int(choice) - 1
                if 0 <= idx < len(speakers):
                    selected_audio_source = speakers[idx].name
                    break
                else:
                    print(f"Invalid selection! Please choose 1-{len(speakers)+1}")
            except ValueError:
                print(f"Invalid input! Please enter a number 1-{len(speakers)+1}")
            except Exception as e:
                print(f"<< Error: {e} >>")
                selected_audio_source = sc.default_speaker().name
                break

    print(f"\n<< Selected audio source: {selected_audio_source} >>")

    # Ask the user to input the casting key
    castingkey = input("\nInput your casting key or type exit to quit the program >> ")
    castingkey = castingkey.lower()
    if castingkey == 'exit':
        exit()

    # Start keyboard listener in a background thread
    listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    listener.start()

    print("\nStarting in 10 seconds. Activate the correct window.")
    time.sleep(7)
    print("\n3")
    time.sleep(1)
    print("2")
    time.sleep(1)
    print("1\n")
    time.sleep(1)

    while True:
        # If the escape key is pressed, exit the program
        if esc_pressed:
            print("<< Exiting >>")
            exit()

        print("\n<< Casting >>")
        # Cast the fishing line
        cast_line(castingkey)
        # Try to find the bobber
        bob_found = find_bob()
        # If the bobber was found
        if bob_found:
            # Reel in the fishing line
            reeled = reel_in(selected_audio_source)
            if reeled:
                continue
        else:
            time.sleep(np.random.uniform(2.3,3.7))
            print("<< Could not find Bob. Trying again. >>")
            continue

if __name__ == "__main__":
    main()

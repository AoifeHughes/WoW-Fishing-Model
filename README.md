# WoW Fishing Bot

**Modified by Aoife Hughes**

An automated fishing bot for World of Warcraft Classic using computer vision and audio detection.

## Overview

This bot automates the fishing process in WoW Classic by:
- **Visual bobber detection** using optimized template matching with OpenCV
- **Audio splash detection** via loopback audio monitoring
- **Smart region scanning** focusing on the center 56% of screen for performance
- **Flexible audio device selection** supporting any output device configuration

## Disclaimer
Utilization of this software is entirely at the discretion of the user. It is crucial to note that any form of automation, inclusive of all botting variants, contravenes the Terms of Service and may precipitate punitive measures such as account suspension or termination. This bot was conceived and developed as a educational endeavor, serving primarily as a learning resource. Consequently, it is unlikely to receive subsequent updates or enhancements post its initial release.

## Installation

Install from the repository:
```bash
git clone https://github.com/AoifeHughes/WoW-Fishing-Model.git
cd WoW-Fishing-Model
pip install -e .
```

Requirements:
- Python 3.8 or higher
- Dependencies (installed automatically): pyautogui, opencv-python, pynput, soundcard, numpy
- System requirement (KDE Plasma): `spectacle` - usually pre-installed, or install with `sudo apt install spectacle` / `sudo pacman -S spectacle`

## Game Configuration
1. Enable the auto loot option in the game settings.
2. Disable all sound options from the game audio settings.
3. Download the "Better Fishing" addon and enable "Enhance sounds" for 100%.
4. Bind your "Fishing" spell to a keyboard button.
5. If you want to be able to fish up BoP items, download the "Leatrix Plus" addon and enable the "Disable Loot Warnings" option from the menu.
6. Find a location with no other fishers as other bobbers might confuse the bot.

## Usage

After installation, run:
```bash
wow-fishing-bot
```

Or:
```bash
python -m wow_fishing_model
```

The bot will prompt you to:
1. Select your audio output device (the one WoW uses)
2. Enter your fishing keybind
3. Then it will start fishing automatically

**Tip:** Use `utils/list_audio_devices.py` to preview available audio devices before running the bot.

## Troubleshooting

### If you get an error message about the Pillow package when you run the script:
- `pip install --upgrade Pillow` or `pip3 install --upgrade Pillow`
- If this doesn't solve the problem, check the Pillow documentation for supported Python versions.

### If the bobber can't be reliably detected:
- Add your own bobber images from the location you're fishing
- Take screenshots and crop them so only the bobber is visible
- Save as .jpg or .png in the `img/` folder
- The bot uses all templates in that folder for matching

## How It Works

### Bobber Detection

The bot uses an optimized computer vision pipeline:

1. **Center Region Scanning** - Only scans the center 75% width × 75% height (56% of screen area) for ~44% performance gain
2. **Bilateral Filtering** - Reduces noise while preserving bobber edges
3. **Template Matching** - Uses TM_CCOEFF_NORMED method (selective, avoids false positives)
4. **Single Scale** - Matches at 1.0x scale only to prevent false positives from multi-scale artifacts

![Bobber Detection Region](docs/final_region_test.png)
*Blue box shows the search region (center 56% of screen). Green box is the detected bobber.*

### False Positive Prevention

The bot is configured to find **exactly one bobber** per frame:

![False Positive Analysis](docs/all_matches_visualization.png)
*Example showing how the optimization prevents multiple false positive detections. Only the actual bobber is detected.*

### Audio Detection

- Monitors selected audio output device via loopback recording
- Detects splash sound when fish bites (threshold: 0.01 peak)
- Displays audio peak value and click timing for debugging
- Supports any audio device (speakers, headphones, virtual cables)

## Project Structure

```
WoW-Fishing-Model/
├── wow_fishing_model/       # Main bot package
│   ├── fishing_bot.py       # Core bot logic
│   ├── __main__.py          # Entry point
│   └── __init__.py
├── img/                     # Bobber templates (add your own here)
│   ├── bob1.jpg
│   ├── bob2.jpg
│   └── ...
├── utils/                   # Utility scripts
│   └── list_audio_devices.py  # List all audio devices
├── docs/                    # Documentation images
├── Test Screenshot/         # Test images for development
└── README.md
```

## Utilities

### List Audio Devices
Preview all available audio output devices:
```bash
python utils/list_audio_devices.py
```

This helps you identify which device to select when the bot starts.

## Technical Details

### Optimizations Applied

1. **Center Region Scanning** - Scans only 56% of screen, ~44% faster
2. **Bilateral Filtering** - Improves matching confidence from 0.7481 → 0.8555
3. **Selective Template Matching** - Uses TM_CCOEFF_NORMED to avoid false positives
4. **No Multi-Scale** - Prevents false positive explosion (35 matches → 1 match)

### Performance

- **Detection time**: ~100-200ms per frame (4K resolution)
- **Confidence threshold**: 0.8 (typically achieves 0.85+)
- **False positive rate**: Near-zero with current configuration
- **Screen resolution**: Tested on 3840×2160, works with any resolution

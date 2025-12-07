#!/usr/bin/env python3
"""
Simple script to list all available audio output devices
"""
import soundcard as sc

def list_all_audio_devices():
    """List all available audio output devices"""
    print("=" * 70)
    print("AUDIO OUTPUT DEVICES")
    print("=" * 70)

    try:
        # Get default speaker
        default = sc.default_speaker()
        print(f"\nDefault Speaker: {default.name}")

        # Get all speakers
        speakers = sc.all_speakers()
        print(f"\nFound {len(speakers)} audio output device(s):\n")

        for i, speaker in enumerate(speakers, start=1):
            is_default = " (DEFAULT)" if speaker.name == default.name else ""
            print(f"[{i}] {speaker.name}{is_default}")

        print("\n" + "=" * 70)
        print("USAGE")
        print("=" * 70)
        print("\nWhen running the fishing bot, select the device that WoW")
        print("is outputting audio to. This is usually:")
        print("  - Your main speakers/headphones")
        print("  - The default audio device")
        print("  - NOT virtual cables unless WoW is routed through them")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    list_all_audio_devices()

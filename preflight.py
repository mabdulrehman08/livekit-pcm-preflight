import argparse
import json
import math
import wave
from pathlib import Path

from livekit import rtc


def inspect_wav(source):
    with wave.open(source, "rb") as audio:
        channels = audio.getnchannels()
        rate = audio.getframerate()
        if audio.getsampwidth() != 2 or channels not in (1, 2) or rate % 50:
            raise ValueError("Expected mono or stereo PCM16 with an integral 20 ms frame size")
        frame_size = rate // 50
        frames = []
        offset = 0
        while pcm := audio.readframes(frame_size):
            if len(pcm) % (2 * channels):
                raise ValueError("Incomplete interleaved sample")
            count = len(pcm) // (2 * channels)
            frame = rtc.AudioFrame(pcm, rate, channels, count)
            stats = []
            for channel in range(channels):
                samples = frame.data[channel::channels]
                stats.append({
                    "peak": max(map(abs, samples)),
                    "rms": round(math.sqrt(sum(s * s for s in samples) / count), 2),
                    "rail_samples": sum(s in (-32768, 32767) for s in samples),
                })
            frames.append({"start_sample": offset, "samples_per_channel": count, "channels": stats})
            offset += count
        if offset != audio.getnframes():
            raise ValueError("WAV data is truncated")
        return {"sample_rate": rate, "duration_seconds": offset / rate, "frames": frames}


def main():
    parser = argparse.ArgumentParser(description="Inspect local PCM before feeding LiveKit.")
    parser.add_argument("wav", type=Path)
    args = parser.parse_args()
    try:
        with args.wav.open("rb") as source:
            print(json.dumps(inspect_wav(source), indent=2))
    except (OSError, ValueError, wave.Error, EOFError) as error:
        parser.exit(2, f"Invalid input: {error}\n")


if __name__ == "__main__":
    main()

# LiveKit PCM preflight

Inspect a local PCM16 WAV in 20 ms [LiveKit AudioFrame](https://docs.livekit.io/reference/python/livekit/rtc/audio_frame.html) chunks before supplying it to a voice application. The JSON report shows per-channel peak, RMS, and counts of samples at the integer limits. A rail count is a clue to possible clipping. A zero peak indicates silence in that frame.

Use a little-endian machine with Python 3.13. Input can be mono or stereo, with a sample rate divisible by 50 (for example, 16 kHz or 48 kHz). The last frame keeps its actual length. Use short captures since the report is kept in memory. The tool does not resample, connect to rooms, invoke a model, or upload audio.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python preflight.py capture.wav
```

Tests synthesize PCM in memory and cover split stereo levels, samples at both integer limits, a short final frame, and malformed input. A disconnected test exercises the SDK frame representation without measuring WebRTC or speech-model behavior.

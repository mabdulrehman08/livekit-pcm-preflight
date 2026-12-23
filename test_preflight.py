import io
import struct
import unittest
import wave

from preflight import inspect_wav


def fixture(samples, channels=1, width=2):
    data = io.BytesIO()
    with wave.open(data, "wb") as audio:
        audio.setparams((channels, width, 16000, 0, "NONE", ""))
        audio.writeframes(samples)
    data.seek(0)
    return data


class PreflightTests(unittest.TestCase):
    def test_stereo_rails_and_short_tail(self):
        pcm = struct.pack("<hh", -32768, 0) * 320 + struct.pack("<hh", 0, 32767)
        result = inspect_wav(fixture(pcm, channels=2))
        first, tail = result["frames"]
        self.assertEqual(first["channels"][0], {"peak": 32768, "rms": 32768, "rail_samples": 320})
        self.assertEqual(first["channels"][1]["peak"], 0)
        self.assertEqual(tail["start_sample"], 320)
        self.assertEqual(tail["samples_per_channel"], 1)
        self.assertEqual(tail["channels"][1]["rail_samples"], 1)
        self.assertEqual(result["duration_seconds"], 321 / 16000)

    def test_rejects_non_pcm16(self):
        with self.assertRaisesRegex(ValueError, "PCM16"):
            inspect_wav(fixture(b"\x00", width=1))

    def test_rejects_truncation(self):
        data = fixture(b"\x00\x00" * 4)
        with self.assertRaisesRegex(ValueError, "truncated"):
            inspect_wav(io.BytesIO(data.getvalue()[:-2]))


if __name__ == "__main__":
    unittest.main()

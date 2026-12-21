import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf
from mixer import Mixer, decode


class OfflineTests(unittest.TestCase):
    def test_mix(self):
        m = Mixer()
        mic = np.full((4, 1), .25, np.float32)
        out = np.empty((4, 2), np.float32)
        monitor = np.empty_like(out)
        clip = np.full((6, 2), .5, np.float32)
        m.play(clip)
        m.render(mic, out, monitor, clip_gain=1)
        np.testing.assert_equal(out, .75)
        np.testing.assert_equal(monitor, .5)
        m.render(mic, out, monitor, clip_gain=1)
        np.testing.assert_equal(out[2:], .25)
        np.testing.assert_equal(monitor[2:], 0)
        m.play(clip)
        m.render(mic, out, monitor, clip_gain=2)
        np.testing.assert_equal(out, 1)
        m.stop()
        m.render(mic, out, monitor)
        np.testing.assert_equal(out, .25)
        np.testing.assert_equal(monitor, 0)

    def test_decode(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.mp3"
            sf.write(path, np.zeros(4410, np.float32), 44100)
            data = decode(path)
            self.assertEqual(data.shape, (4800, 2))
            self.assertEqual(data.dtype, np.float32)
            sf.write(path, data, 48000, format="WAV")
            with self.assertRaises(ValueError):
                decode(path)

    def test_virtual_route(self):
        from contextlib import nullcontext
        from unittest.mock import Mock
        from routing import route
        driver = Mock()
        driver.query_devices.side_effect = lambda i, d: dict(
            hostapi=0, name=["Mic", "CABLE Input (VB-Audio Virtual Cable)", "Headset"][i])
        driver.query_hostapis.return_value = {"name": "Windows WASAPI"}
        driver.Stream.return_value = nullcontext()
        driver.OutputStream.return_value = nullcontext()
        mixer = Mixer()
        with self.assertRaises(ValueError), route(mixer, 0, 2, driver=driver):
            pass
        driver.Stream.assert_not_called()
        with route(mixer, 0, 1, 2, driver=driver):
            mixer.play(np.full((480, 2), .5, np.float32))
            out = np.empty((480, 2), np.float32)
            mic = np.full((480, 1), .25, np.float32)
            driver.Stream.call_args.kwargs["callback"](mic, out, 480, None, None)
            np.testing.assert_allclose(out, .575)
            driver.OutputStream.call_args.kwargs["callback"](out, 480, None, None)
            np.testing.assert_allclose(out, .325)

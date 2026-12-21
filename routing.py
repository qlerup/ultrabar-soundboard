"""Explicit opt-in WASAPI stream. Never select a default device on failure."""
from contextlib import ExitStack, contextmanager
from queue import Empty, Full, Queue

import numpy as np
from mixer import RATE


@contextmanager
def route(mixer, microphone, cable, headphones=None, *, driver=None):
    """Use explicit device indices selected by the local user."""
    if driver is None:
        import sounddevice as driver

    def device(index, direction):
        if type(index) is not int or index < 0:
            raise ValueError("Choose an audio device")
        info = driver.query_devices(index, direction)
        if driver.query_hostapis(info["hostapi"])["name"] != "Windows WASAPI":
            raise ValueError("Select Windows WASAPI devices")
        return info["name"].casefold()

    if "cable" in device(microphone, "input"):
        raise ValueError("Choose a physical microphone")
    target = device(cable, "output")
    if not target.startswith("cable input") or "vb-audio" not in target:
        raise ValueError("Select CABLE Input (VB-Audio Virtual Cable)")
    if headphones is not None and "cable" in device(headphones, "output"):
        raise ValueError("Monitor through headphones")

    frames = 480
    scratch = np.empty((frames, 2), np.float32)
    queue = Queue(maxsize=4)

    def mix(mic, out, count, timing, status):
        mixer.render(mic, out, scratch)
        if headphones is not None:
            try:
                queue.put_nowait(scratch.copy())
            except Full:
                pass

    def listen(out, count, timing, status):
        try:
            out[:] = queue.get_nowait()
        except Empty:
            out.fill(0)

    options = dict(samplerate=RATE, blocksize=frames, dtype="float32",
                   extra_settings=driver.WasapiSettings(auto_convert=True))
    with ExitStack() as stack:
        if headphones is not None:
            stack.enter_context(driver.OutputStream(device=headphones, channels=2,
                                                    callback=listen, **options))
        stream = driver.Stream(device=(microphone, cable), channels=(1, 2),
                               callback=mix, **options)
        yield stack.enter_context(stream)

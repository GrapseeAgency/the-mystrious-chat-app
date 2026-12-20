#!/usr/bin/env python3
"""Create a new, disposable iPhone 16 / iOS 18.5 and add one generated QA photo.

stdout is the new UDID. Never accepts an existing device, reads any library or
uses an external image. The caller owns cleanup of that UDID after its XCTest.
"""
import binascii
import struct
import subprocess
import sys
import tempfile
import uuid
import zlib
from pathlib import Path


def swatch():
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", binascii.crc32(kind + data))
    header = struct.pack(">IIBBBBB", 96, 64, 8, 2, 0, 0, 0)
    line = b"\0" + b"\xfb\x14\x17" * 32 + b"\x12\xea\x17" * 32 + b"\x13\x1a\xf5" * 32
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(line * 64)) + chunk(b"IEND", b"")


def prepare():
    if sys.platform != "darwin":
        raise SystemExit("An Apple simulator host is required.")
    simctl = ["xcrun", "simctl"]
    name = "PulseUpdatesPhotoQA-" + uuid.uuid4().hex
    target = str(uuid.UUID(subprocess.check_output(simctl + [
        "create", name, "com.apple.CoreSimulator.SimDeviceType.iPhone-16",
        "com.apple.CoreSimulator.SimRuntime.iOS-18-5"], text=True).strip())).upper()
    try:
        # Tie the opt-in to the precise device we created. A test launched on a
        # normal phone, an old simulator, or an Xcode clone must never open Photos.
        subprocess.run(simctl + ["rename", target, "PulseUpdatesPhotoQA-" + target], check=True, stdout=sys.stderr)
        subprocess.run(simctl + ["boot", target], check=True, stdout=sys.stderr)
        subprocess.run(simctl + ["bootstatus", target, "-b"], check=True, stdout=sys.stderr)
        with tempfile.TemporaryDirectory(prefix="pulse-updates-qa-") as directory:
            file = Path(directory, "Pulse-Updates-Three-Stripes.png")
            file.write_bytes(swatch())
            subprocess.run(simctl + ["addmedia", target, str(file)], check=True, stdout=sys.stderr)
        print(target, flush=True)
    except BaseException:
        subprocess.run(simctl + ["delete", target], check=False, stdout=sys.stderr)
        raise


if __name__ == "__main__":
    prepare()

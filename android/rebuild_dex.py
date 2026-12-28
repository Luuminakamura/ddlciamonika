"""Optional build for changes to recovered Android classes. Requires Java and Smali 2.5."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def assemble(base):
    cp = os.environ["SMALI_CP"]
    result = {}
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        for name in ("classes", "classes2"):
            src = root / name
            if name == "classes":
                # Keep the Chaquopy runtime classes provided by the pinned base.
                original = root / "original.dex"
                original.write_bytes(base.read("classes.dex"))
                subprocess.run(
                    [
                        "java",
                        "-cp",
                        cp,
                        "org.jf.baksmali.Main",
                        "d",
                        str(original),
                        "-o",
                        str(src),
                    ],
                    check=True,
                )
            shutil.copytree(
                Path(__file__).resolve().parent / "recovered" / name / "br",
                src / "br",
                dirs_exist_ok=True,
            )
            dex = root / (name + ".dex")
            subprocess.run(
                [
                    "java",
                    "-cp",
                    cp,
                    "org.jf.smali.Main",
                    "a",
                    "--api",
                    "26",
                    str(src),
                    "-o",
                    str(dex),
                ],
                check=True,
            )
            result[dex.name] = dex.read_bytes()
    return result

"""Exercise the previous updater offline with the four local candidate names."""

import io
import json
import sys
import tempfile
from unittest.mock import patch
from zipfile import ZipFile

from build_release import DIST, verified


def run():
    old = verified(
        "ConversaLivre-Android-v0.2.11-release.apk",
        "bb027c30545b00f19e037206fd1ea2c0290320110393c0c759ee71c00513c093",
    )
    with old, tempfile.TemporaryDirectory() as directory:
        with ZipFile(io.BytesIO(old.read("assets/chaquopy/app.imy"))) as archive:
            archive.extractall(directory)
        sys.path.insert(0, directory)
        import server

        files = sorted(DIST.glob("ConversaLivre-*v0.3.3.zip")) + list(
            DIST.glob("ConversaLivre-*v0.3.3-release.apk")
        )
        assert len(files) == 4
        release = dict(tag_name="v0.3.3", assets=[dict(name=p.name) for p in files])
        with patch.object(server, "build_opener") as opener:
            opener.return_value.open.return_value.__enter__.return_value.read.return_value = json.dumps(
                release
            )
            for mobile, lang, prefix in [
                (True, "pt-BR", "Android-"),
                (False, "pt-BR", "PT-BR-"),
                (False, "es", "ES-"),
                (False, "en", ""),
            ]:
                name = (
                    "ConversaLivre-"
                    + prefix
                    + "v0.3.3"
                    + ("-release.apk" if mobile else ".zip")
                )
                assert server.check_update(mobile, lang).endswith("/" + name)
                print(name, "OK")


if __name__ == "__main__":
    run()

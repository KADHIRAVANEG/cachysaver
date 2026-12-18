"""Verify updater release validation and failure handling without network access."""
import io
import json
import os
import runpy
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
module = runpy.run_path(str(root / "bin/cachysaver-update"))
main = module["main"]
with tempfile.TemporaryDirectory() as temp:
    data = Path(temp)
    installed = data / "cachysaver"
    main.__globals__["__file__"] = str(installed / "bin/cachysaver-update")
    config = data / "config/cachysaver"
    config.mkdir(parents=True)
    (config / "noctalia-integration").touch()
    with patch.dict(os.environ, XDG_DATA_HOME=temp, XDG_CONFIG_HOME=str(data / "config")):
        def response(tag):
            return io.BytesIO(json.dumps({"tag_name": tag}).encode())
        with patch("urllib.request.urlopen", return_value=response("v0.12.10")), patch("subprocess.run") as run:
            main()
            assert run.call_count == 2
            assert "--widget" in run.call_args.args[0]
            assert run.call_args.kwargs["stdin"] == subprocess.DEVNULL
        with patch("urllib.request.urlopen", return_value=response("--upload-pack=evil")), patch("subprocess.run") as run:
            try:
                main()
                raise AssertionError("invalid release accepted")
            except ValueError:
                pass
            run.assert_not_called()
        with patch("urllib.request.urlopen", return_value=response("v0.12.10")), patch("subprocess.run", side_effect=subprocess.CalledProcessError(1, "git")) as run:
            try:
                main()
                raise AssertionError("failed download accepted")
            except subprocess.CalledProcessError:
                pass
            assert run.call_count == 1
print("updater integration selection, invalid release and download failure: PASS")

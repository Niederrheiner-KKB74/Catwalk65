# Stage 1a stable

CATWALK.PRG is the exact owner-tested AMI.PRG (v0.1). On the verified D81 image use `LOAD "CATWALK",8` then `RUN`. Joystick port 2, fire 1 to start. See [test notes](../../docs/stage1a.md).

Rebuild from the repository root with Java, Python 3 and KickAss65CE02-5.25.jar in tools/bin using `python3 tools/build.py`. From build run `sha256sum -c ../releases/stage1a/SHA256SUMS`.


#!/usr/bin/env bash
set -euo pipefail

# Idempotent, timeout-immune FFmpeg + FFprobe installer for GitHub Actions (Ubuntu 24.04 / 26.04).
# Prevents exit code 124 hangs on flaky Azure Ubuntu apt mirrors and drops the retired 300MB fonts-noto-cjk blocker.
if command -v ffmpeg >/dev/null 2>&1 && command -v ffprobe >/dev/null 2>&1; then
  exit 0
fi

APT_OPTS="${APT_OPTS:--o Acquire::ForceIPv4=true -o Acquire::http::Timeout=20 -o Acquire::https::Timeout=20 -o Acquire::Retries=2}"

try_apt_ffmpeg() {
  timeout 60 sudo apt-get update -qq $APT_OPTS && \
  timeout 90 sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq $APT_OPTS --no-install-recommends ffmpeg
}

if ! try_apt_ffmpeg; then
  echo "[deps] Primary apt mirror stalled or failed; switching to archive.ubuntu.com..."
  sudo sed -i 's|azure\.archive\.ubuntu\.com|archive.ubuntu.com|g' /etc/apt/sources.list /etc/apt/sources.list.d/* 2>/dev/null || true
  if ! try_apt_ffmpeg; then
    echo "[deps] apt-get unavailable; falling back to static-ffmpeg (ffmpeg + ffprobe)..."
    pip install --timeout 30 --retries 3 --quiet static-ffmpeg || true
    eval "$(python - <<'PY'
import shlex, shutil
try:
    import static_ffmpeg
    static_ffmpeg.add_paths()
except Exception:
    pass
print(f"FF_BIN={shlex.quote(shutil.which('ffmpeg') or '')}")
print(f"FP_BIN={shlex.quote(shutil.which('ffprobe') or '')}")
PY
)"
    [ -n "${FF_BIN:-}" ] && [ -x "$FF_BIN" ] && sudo ln -sf "$FF_BIN" /usr/local/bin/ffmpeg
    [ -n "${FP_BIN:-}" ] && [ -x "$FP_BIN" ] && sudo ln -sf "$FP_BIN" /usr/local/bin/ffprobe
  fi
fi

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "[deps] static-ffmpeg unavailable; falling back to PyPI imageio-ffmpeg..."
  pip install --timeout 30 --retries 3 --quiet imageio-ffmpeg
  FF_BIN=$(python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())" 2>/dev/null || true)
  if [ -n "$FF_BIN" ] && [ -x "$FF_BIN" ]; then
    sudo ln -sf "$FF_BIN" /usr/local/bin/ffmpeg
  fi
fi

ffmpeg -version | head -n 1
if command -v ffprobe >/dev/null 2>&1; then
  ffprobe -version | head -n 1
fi

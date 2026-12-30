#!/bin/bash
# Prepares a fresh machine for the reel engine. Usage: setup.sh WORKDIR   (then use WORKDIR/v/bin/python)
set -e; W=${1:?workdir}; mkdir -p "$W"/{matte,parts}
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
[ -x "$W/v/bin/python" ] || python3 -m venv "$W/v"
"$W/v/bin/pip" install -q numpy scipy soundfile opencv-python-headless uharfbuzz fonttools skia-python onnxruntime librosa sherpa-onnx openvino
[ -s "$W/rvm.onnx" ] || curl -sSL -o "$W/rvm.onnx" https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
[ -s "$W/biref-lite.onnx" ] || curl -sSL -o "$W/biref-lite.onnx" https://github.com/danielgatis/rembg/releases/download/v0.0.0/BiRefNet-general-bb_swin_v1_tiny-epoch_232.onnx
"$W/v/bin/python" -c "import skia,cv2,uharfbuzz,onnxruntime,scipy,soundfile,librosa,sherpa_onnx; print('ready')"

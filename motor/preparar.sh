#!/bin/bash
# Instala lo necesario (una vez por sesion). Uso: bash preparar.sh
python3 -c "import bpy" 2>/dev/null || pip install --break-system-packages bpy || echo "bpy necesita la version de Python que indique PyPI"
python3 -c "import scipy,soundfile,PIL" 2>/dev/null || pip install --break-system-packages scipy soundfile pillow
pip install --break-system-packages sherpa-onnx >/dev/null 2>&1
ASR=$HOME/.cache/asr; mkdir -p $ASR; cd $ASR
[ -d sherpa-onnx-whisper-small ] || { curl -sSL -o s.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2 && tar xjf s.tar.bz2 && rm s.tar.bz2; }
which ffmpeg; python3 -c "import bpy;print('Blender',bpy.app.version_string)"

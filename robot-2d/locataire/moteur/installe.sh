#!/bin/bash
# Outils du robot, sans dépendre d'un seul serveur. NE PAS MODIFIER.
set -e
pip install -q --retries 5 -r besoins.txt imageio-ffmpeg "$@"
sudo ln -sf "$(python -c 'import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())')" /usr/local/bin/ffmpeg
ffmpeg -version | head -1
if ! python -c "import skia" 2>/dev/null; then
  for m in "" azure.archive.ubuntu.com archive.ubuntu.com fr.archive.ubuntu.com mirrors.edge.kernel.org; do
    if [ -n "$m" ]; then printf 'deb http://%s/ubuntu %s main universe\n' "$m" "$(. /etc/os-release; echo $VERSION_CODENAME)" | sudo tee /tmp/s.list > /dev/null; o="-o Dir::Etc::sourcelist=/tmp/s.list -o Dir::Etc::sourceparts=-"; else o=""; fi
    sudo DEBIAN_FRONTEND=noninteractive timeout -k 5 60 bash -c "apt-get $o -o Acquire::http::Timeout=10 update -qq; apt-get $o -o Acquire::http::Timeout=10 install -y -qq --no-install-recommends libgl1 libegl1 libfontconfig1 > /dev/null" && break || echo "serveur suivant"
  done
fi
python -c "import skia; print('dessin', skia.__version__)"

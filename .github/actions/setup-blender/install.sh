#!/bin/bash
#
# Install the official Linux build of Blender $VERSION into /opt/blender and
# link it onto the PATH, for action.yml. The archive is downloaded into
# $RUNNER_TEMP unless the cache restored it ($CACHED is true), and is checked
# against $SHA256 either way.

set -euo pipefail

archive="blender-$VERSION-linux-x64.tar.xz"
series=${VERSION%.*}
download="$RUNNER_TEMP/$archive"

if [ "${CACHED:-}" != "true" ]; then
    # download.blender.org answers 403 when many jobs ask at once: retry on any
    # error, waiting 1, 2, 4... seconds
    curl -fsSL --retry 6 --retry-all-errors -o "$download" \
        "https://download.blender.org/release/Blender$series/$archive"
fi
echo "$SHA256  $download" | sha256sum -c -

sudo mkdir -p /opt/blender
sudo tar -xJf "$download" -C /opt/blender --strip-components=1
sudo ln -sf /opt/blender/blender /usr/local/bin/blender
blender --version | head -n 1

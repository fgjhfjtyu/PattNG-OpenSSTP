#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
DIR=V2rayNG/vendor/SoftEther-Android-Module
[[ -d $DIR/.git ]] || git clone --depth 1 --recurse-submodules --branch "${SOFTETHER_REF:-main}" \
    https://github.com/hoang-rio/SoftEther-Android-Module.git "$DIR"
git -C "$DIR" submodule update --init --recursive
python3 softether/prepare.py "$DIR"
bash softether/build-openssl.sh

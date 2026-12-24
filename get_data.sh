#!/bin/sh
# Downloads both public datasets into data/ (about 21 GB) and verifies PhysioNet checksums.
set -eu
cd "$(dirname "$0")"
mkdir -p data/ltmm data/plos0197091
curl -fsSL -o data/plos0197091/s1.xlsx \
  "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0197091.s001"
cd data/ltmm
base=https://physionet.org/files/ltmm/1.0.0
curl -fsSL -O "$base/SHA256SUMS.txt"
awk '{print $2}' SHA256SUMS.txt | while read -r f; do
  mkdir -p "$(dirname "$f")"
  [ -s "$f" ] || curl -fsSL -o "$f" "$base/$f"
done
shasum -a 256 -c --quiet SHA256SUMS.txt
echo "Data ready."

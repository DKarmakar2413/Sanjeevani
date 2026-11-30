#!/bin/bash
# Rebuild the fine-tuned weights from the <100 MB parts in weights/ (GitHub's per-file limit) and put them where the
# code loads them from. Safe to re-run; each file is checked against its SHA-256.
#   bash scripts/assemble_weights.sh
set -euo pipefail
cd "$(dirname "$0")/.."
build() {  # build <weights subdir> <file name> <destination dir>
    local src="weights/$1" name="$2" dst="$3"
    mkdir -p "$dst"
    find "$src" -maxdepth 1 -type f ! -name "$name.part*" ! -name "*.sha256" -exec cp {} "$dst/" \;
    if [ -f "$dst/$name" ] && (cd "$dst" && sha256sum -c --status "$OLDPWD/$src/$name.sha256"); then
        echo "ok (already built)  $dst/$name"; return
    fi
    cat "$src/$name".part* > "$dst/$name"
    (cd "$dst" && sha256sum -c "$OLDPWD/$src/$name.sha256")
}
build prakriti_lora adapter_model.safetensors evaluation/robustness_task/step3/models/aug_seed42/lora_adapters
build skin_dinov2 model.safetensors chatbot/vision/models/dermnet_dinov2
echo "weights ready"

#!/bin/bash
# Launch the merged Rudra chatbot (Prakriti + skin) on the first completely free GPU (GPUs are shared). Extra args go to app.py.
#   bash chatbot/run.sh                 -> http://127.0.0.1:7861 (tunnel: ssh -L 7861:127.0.0.1:7861 <server>)
#   bash chatbot/run.sh --mock          -> no GPU, fake assessment
cd "$(dirname "$0")/.."
PY=${PYTHON:-python}  # set PYTHON=/path/to/env/bin/python to pick an environment
if [[ " $* " != *" --mock "* ]]; then
    busy=$(nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | sort -u)
    gpu=$(nvidia-smi --query-gpu=index,uuid,memory.used --format=csv,noheader,nounits | while IFS=", " read i u m; do [ "$i" = "0" ] && continue  # GPU 0 is reserved: use GPUs 1-6 only
        echo "$busy" | grep -q "$u" || [ "$m" -ge 500 ] || echo $i; done | head -n1)
    [ -z "$gpu" ] && { echo "no free GPU right now"; exit 1; }
    echo "using GPU $gpu"
    export CUDA_VISIBLE_DEVICES=$gpu PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
fi
exec $PY chatbot/app_rudra.py "$@"

#!/bin/bash
#SBATCH -J sm_download
#SBATCH -p short
#SBATCH --account=cs7980.202710
#SBATCH -c 4
#SBATCH --mem=8G
#SBATCH -t 02:00:00
#SBATCH -o /scratch/zhang.zhiqi2/jlens/381_stage13/logs/secondmodel/download_%j.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=zhang.zhiqi2@northeastern.edu
# X3 second model: download Qwen/Qwen3-14B (bf16 safetensors + config + tokenizer) into HF_HOME. Only job with HF_HUB_OFFLINE unset.
export HF_HOME=/scratch/zhang.zhiqi2/hf PYTHONUNBUFFERED=1 HF_HUB_ENABLE_HF_TRANSFER=0
unset HF_HUB_OFFLINE
echo "$(date -Is) download job $SLURM_JOB_ID on $(hostname)"
timeout 20 curl -sI https://huggingface.co | head -3 || echo "WARN no internet from compute node"
/home/zhang.zhiqi2/conda-envs/jlens/bin/python -u - <<'PY'
from huggingface_hub import snapshot_download, HfApi
info = HfApi().model_info('Qwen/Qwen3-14B'); print('remote sha', info.sha, flush=True)
p = snapshot_download('Qwen/Qwen3-14B', revision=info.sha, allow_patterns=['*.json', '*.safetensors', '*.txt', 'merges.txt', 'vocab.json', 'LICENSE'], max_workers=4)
print('snapshot', p, flush=True)
PY
RC=$?
du -sh $HF_HOME/hub/models--Qwen--Qwen3-14B 2>/dev/null
echo "$(date -Is) exit $RC"; exit $RC

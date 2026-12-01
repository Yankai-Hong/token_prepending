#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

mode=${1:?用法: bash scripts/run_sts.sh dev或test 配置键 [配置文件]}
key=${2:?缺少配置键}
config=${3:-configs/$mode.yaml}

if [[ "$mode" != "dev" && "$mode" != "test" ]]; then
  echo "mode 必须是 dev 或 test" >&2
  exit 1
fi

if [[ ! -f "$config" ]]; then
  echo "配置文件不存在: $config" >&2
  exit 1
fi

mkdir -p /root/autodl-tmp/tp-artifacts/runs
run=$(mktemp -d "/root/autodl-tmp/tp-artifacts/runs/${mode}-${key}-XXXXXXXX")
echo "本次输出目录: $run"

export CUDA_VISIBLE_DEVICES=0
export TP_FP16=1
export TP_DEV_BATCH="${TP_DEV_BATCH:-16}"
export TP_PREDICTIONS="$run/predictions.jsonl"

git rev-parse HEAD > "$run/commit.txt"
cp "$config" "$run/config.yaml"
printf 'mode=%s\nkey=%s\nTP_FP16=%s\nTP_DEV_BATCH=%s\n' \
  "$mode" "$key" "$TP_FP16" "$TP_DEV_BATCH" > "$run/settings.txt"

start=$(date +%s)

python -u evaluate.py --config "$key" --config_file "$config" \
  2>&1 | tee "$run/run.log"

echo "$(( $(date +%s) - start ))" > "$run/elapsed_seconds.txt"

python scripts/score_predictions.py "$mode" "$run/predictions.jsonl" \
  | tee "$run/scores.csv"

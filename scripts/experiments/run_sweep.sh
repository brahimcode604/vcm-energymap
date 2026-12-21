#!/bin/bash
source ~/AI-Projects/env_vcmrs.sh
for CFG in eval_bd_vcmrs eval_traffic_vcmrs; do
  for Q in 22 27 32 37 42; do
    echo "=== $CFG QP=$Q $(date) ==="
    compressai-remote-inference --config-name $CFG \
      codec=vcmrs codec.encoder_config.qp=$Q \
      misc.device.nn_parts=cpu ++codec.device=cpu \
      dataset.settings.linear_mapper=False \
      pipeline.output_dir_root=$HOME/AI-Projects/results_remote \
      > ~/logs_${CFG}_qp$Q.log 2>&1
    tail -4 ~/logs_${CFG}_qp$Q.log
    sleep 120   # pause de refroidissement
  done
done

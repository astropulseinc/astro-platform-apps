#!/bin/sh
# Trains with Oumi, then copies the final model from the checkpoints folder to the output folder.
set -e
oumi train -c train.yaml --training.output_dir "$ASTRO_CHECKPOINT_DIR"
find "$ASTRO_CHECKPOINT_DIR" -maxdepth 1 -type f ! -name '.*' -exec cp {} "$ASTRO_OUTPUT_DIR"/ \;
ls "$ASTRO_OUTPUT_DIR"

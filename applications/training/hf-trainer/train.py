"""Fine-tune a causal language model with the Hugging Face Trainer, as an AstroPulse training run.

The run gives the script its inputs and folders:
  /workspace/model       the base model (baseModel)
  /workspace/data        the dataset (dataset): JSON or JSON Lines records of instruction, input and output
  ASTRO_CHECKPOINT_DIR   checkpoints; a restarted run resumes from the latest one here
  ASTRO_OUTPUT_DIR       the final model, in Hugging Face layout
"""
import glob
import json
import os

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, DataCollatorForLanguageModeling, Trainer, TrainingArguments
from transformers.trainer_utils import get_last_checkpoint

MODEL = "/workspace/model"
DATA = "/workspace/data"
CHECKPOINTS = os.environ["ASTRO_CHECKPOINT_DIR"]
OUTPUT = os.environ["ASTRO_OUTPUT_DIR"]
SAMPLES = int(os.environ.get("SAMPLES", "64"))
MAX_STEPS = int(os.environ.get("MAX_STEPS", "20"))
SAVE_STEPS = int(os.environ.get("SAVE_STEPS", "5"))
MAX_LENGTH = int(os.environ.get("MAX_LENGTH", "128"))


def records():
    found = []
    for path in sorted(glob.glob(os.path.join(DATA, "**", "*.json*"), recursive=True)):
        with open(path) as f:
            if path.endswith(".jsonl"):
                found += [json.loads(line) for line in f if line.strip()]
            else:
                found += json.load(f)
        if len(found) >= SAMPLES:
            break
    if not found:
        raise SystemExit(f"No JSON or JSON Lines records under {DATA}.")
    return found[:SAMPLES]


def text(record):
    prompt = record["instruction"] + ("\n\n" + record["input"] if record.get("input") else "")
    return f"### Instruction:\n{prompt}\n\n### Response:\n{record['output']}"


class Examples(torch.utils.data.Dataset):
    def __init__(self, tokenizer):
        self.encoded = tokenizer([text(r) for r in records()], truncation=True, max_length=MAX_LENGTH)

    def __len__(self):
        return len(self.encoded["input_ids"])

    def __getitem__(self, i):
        return {key: values[i] for key, values in self.encoded.items()}


def main():
    tokenizer = AutoTokenizer.from_pretrained(MODEL)
    tokenizer.pad_token = tokenizer.pad_token or tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL)
    args = TrainingArguments(
        output_dir=CHECKPOINTS,
        max_steps=MAX_STEPS,
        save_strategy="steps",
        save_steps=SAVE_STEPS,
        save_total_limit=2,
        logging_steps=1,
        per_device_train_batch_size=2,
        learning_rate=2e-5,
        dataloader_num_workers=0,
        seed=7,
    )
    trainer = Trainer(model=model, args=args, train_dataset=Examples(tokenizer),
                      data_collator=DataCollatorForLanguageModeling(tokenizer, mlm=False))
    trainer.train(resume_from_checkpoint=get_last_checkpoint(CHECKPOINTS))
    trainer.save_model(OUTPUT)
    tokenizer.save_pretrained(OUTPUT)


if __name__ == "__main__":
    main()

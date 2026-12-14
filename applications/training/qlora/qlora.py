import glob, os
import torch
from datasets import load_dataset
from peft import LoraConfig, PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from transformers.trainer_utils import get_last_checkpoint
from trl import SFTConfig, SFTTrainer

MODEL, DATA = "/workspace/model", "/workspace/data"
CHECKPOINTS, OUTPUT = os.environ["ASTRO_CHECKPOINT_DIR"], os.environ["ASTRO_OUTPUT_DIR"]

dataset = load_dataset("json", data_files=sorted(glob.glob(f"{DATA}/**/*.jsonl", recursive=True)), split="train")
tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, quantization_config=BitsAndBytesConfig(
    load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.bfloat16))

trainer = SFTTrainer(
    model=model, train_dataset=dataset, processing_class=tokenizer,
    peft_config=LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, task_type="CAUSAL_LM", target_modules="all-linear"),
    args=SFTConfig(output_dir=CHECKPOINTS, num_train_epochs=1, per_device_train_batch_size=4,
                   gradient_accumulation_steps=4, learning_rate=2e-4, save_steps=100, save_total_limit=2, bf16=True),
)
trainer.train(resume_from_checkpoint=get_last_checkpoint(CHECKPOINTS))
trainer.save_model(f"{CHECKPOINTS}/adapter")

base = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.bfloat16)
PeftModel.from_pretrained(base, f"{CHECKPOINTS}/adapter").merge_and_unload().save_pretrained(OUTPUT)
tokenizer.save_pretrained(OUTPUT)

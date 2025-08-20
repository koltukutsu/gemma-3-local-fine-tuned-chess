from datasets import load_dataset
from unsloth import FastModel, to_sharegpt
from unsloth.chat_templates import standardize_data_formats
from trl import SFTTrainer, SFTConfig
import torch

print("Starting Gemma 3 270m Chess Fine-tuning...")
print("=" * 50)

# 1) initiation of the model
print("\n1) Initializing the model...")
MODEL = "unsloth/gemma-3-270m-it"
print(f"Model selected: {MODEL}")

model, tokenizer = FastModel.from_pretrained(
    model_name=MODEL,
    max_seq_length=2048,
    dtype=None,
    load_in_4bit=False,
    full_finetuning=False
)
print("✓ Model and tokenizer loaded successfully")

# 2) Defining the LoRA config
print("\n2) Configuring LoRA parameters...")
# we use Unsloth's PEFT and specify:
# - The model
# - LoRA low-rank (r)
# - Layers for fine-tuning (target_modules)

model = FastModel.get_peft_model(
    model,
    r=128,
    target_modules = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj"],
    use_gradient_checkpointing="unsloth",
    lora_alpha=128,
    lora_dropout=0,
    bias="none",
    random_state=3407,
    use_rslora=False,
    loftq_config=None
)
print("✓ LoRA configuration applied to model")
print(f"  - Rank (r): 128")
print(f"  - Target modules: q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj")

# 3) loading the dataset
print("\n3) Loading the chess dataset...")
# We'll fine-tune Gemma 3 to make it extremly smart at playing chess.

# Given a set of previous move (one move missing) & the final result it has to predict the missing move.

# In order to do this we're using the ChessInstruct dataset from HuggingFace.

dataset_name = "Thytu/ChessInstruct"
print(f"Dataset: {dataset_name}")

dataset = load_dataset(dataset_name, split="train[:10000]")
print(f"✓ Loaded {len(dataset)} training examples")

print("Sample data point:")
print(dataset[0])

# 4) Preparing the dataset for training
print("\n4) Preparing dataset for training...")
# We need to convert the dataset into a format that can be used for training.
# We'll use the `format_for_training` method to do this.

dataset = load_dataset("Thytu/ChessInstruct", split="train")
print(f"✓ Full dataset loaded: {len(dataset)} examples")

dataset = standardize_data_formats(dataset)
print("✓ Dataset formats standardized")

def convert_to_chatml(example):
    return {
        "conversations": [
            {"role": "system", "content": example["task"]},
            {"role": "user", "content": example["input"]},
            {"role": "assistant", "content": example["expected_output"]}
        ]
    }

dataset = dataset.map(convert_to_chatml)
print("✓ Dataset converted to ChatML format")

# 5) Define trainer
print("\n5) Configuring trainer...")

trainer = SFTTrainer(
    model = model,
    tokenizer = tokenizer,
    train_dataset = dataset,
    dataset_text_field = "conversations",
    max_seq_length = 2048,
    dataset_num_proc = 2,
    packing = False,
    args = SFTConfig(
        per_device_train_batch_size=2,
        gradient_accumulation_steps=4,
        warmup_steps=5,
        max_steps=100,
        logging_steps=1,
        optim="adamw_8bit",
        weight_decay=0.01,
        lr_scheduler_type="linear",
        seed=3407,
        output_dir="outputs",
        learning_rate = 5e-5,
        fp16=not torch.cuda.is_bf16_supported(),
        bf16=torch.cuda.is_bf16_supported(),
        save_strategy="steps",
        save_steps=25,
        evaluation_strategy="no",
        report_to="none"
    )
)
print("✓ SFT Trainer configured")
print(f"  - Max steps: 100")
print(f"  - Batch size: 2")
print(f"  - Learning rate: 5e-5")
print(f"  - Using {'bf16' if torch.cuda.is_bf16_supported() else 'fp16'} precision")

# 6) training
print("\n6) Starting training...")
print("=" * 50)
# the loss is generally decreasing with steps, which means the model is being
# fine-tuned correctly

trainer_stats = trainer.train()

print("\n" + "=" * 50)
print("Training completed!")
print(f"Training statistics: {trainer_stats}")

# 7) Save the fine-tuned model
print("\n7) Saving the fine-tuned model...")
model_save_path = "./chess_gemma_model"
tokenizer_save_path = "./chess_gemma_tokenizer"

# Save the model and tokenizer
model.save_pretrained(model_save_path)
tokenizer.save_pretrained(tokenizer_save_path)

print(f"✓ Model saved to: {model_save_path}")
print(f"✓ Tokenizer saved to: {tokenizer_save_path}")

# Also save in GGUF format for potential use
print("\n8) Saving model in GGUF format...")
model.save_pretrained_gguf(model_save_path + "_gguf", tokenizer, quantization_method="q4_k_m")
print(f"✓ GGUF model saved to: {model_save_path}_gguf")

print("\n" + "=" * 50)
print("🎯 CHESS TRAINING COMPLETE!")
print("Your Gemma 3 270m model is now ready for chess battles!")
print("=" * 50)
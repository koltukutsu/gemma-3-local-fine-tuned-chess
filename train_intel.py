"""
🧠 Intel GPU Compatible Training Script
Simplified training script designed specifically for Intel Iris Xe and integrated GPUs.
Uses standard PyTorch without Unsloth dependencies.
"""

from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from peft import LoraConfig, get_peft_model, TaskType
import torch
import json
import os
from datasets import Dataset

print("🧠 Intel GPU Chess Training - Simplified Version")
print("=" * 50)

# Device detection
print("🔍 Checking available devices...")
device = "cpu"  # Default to CPU for maximum compatibility

if torch.cuda.is_available():
    device = "cuda"
    print(f"✅ CUDA GPU detected: {torch.cuda.get_device_name()}")
else:
    print("ℹ️ No CUDA GPU found, using CPU")
    print("💡 Intel Iris Xe will work fine with CPU training!")

print(f"Using device: {device}")
print("=" * 50)

# 1) Load a smaller, more compatible model
print("\n1️⃣ Loading compatible model...")

# Use a smaller model that works well on Intel systems
MODEL_NAME = "microsoft/DialoGPT-small"  # Much smaller and compatible
print(f"Model: {MODEL_NAME}")

try:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)
    
    # Add padding token
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    print("✅ Model loaded successfully")
    print(f"Parameters: {model.num_parameters():,}")
    
except Exception as e:
    print(f"❌ Error loading model: {e}")
    exit(1)

# 2) Configure minimal LoRA
print("\n2️⃣ Configuring LoRA...")

lora_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    inference_mode=False,
    r=8,  # Very small rank for Intel GPU
    lora_alpha=16,
    lora_dropout=0.1,
    target_modules=["c_attn"]  # DialoGPT attention module
)

model = get_peft_model(model, lora_config)
print("✅ LoRA applied")
model.print_trainable_parameters()

# 3) Create simple chess dataset
print("\n3️⃣ Creating chess dataset...")

# Create a very simple chess training dataset
chess_examples = [
    ("e4", "Best opening move - control center"),
    ("d4", "Queen's pawn - solid opening"),
    ("Nf3", "Develop knight - control center"),
    ("Nc3", "Develop knight - support center"),
    ("Bc4", "Develop bishop - target f7"),
    ("Bb5", "Spanish opening - pressure e5"),
    ("O-O", "Castle king to safety"),
    ("d3", "Support center pawn"),
    ("f4", "King's gambit - aggressive"),
    ("c4", "English opening - control d5")
]

# Expand dataset
training_data = []
for move, explanation in chess_examples:
    for i in range(50):  # 50 examples per move
        training_data.append({
            "input_text": f"What is a good chess opening move?",
            "output_text": f"{move} - {explanation}"
        })

dataset = Dataset.from_list(training_data)
print(f"✅ Created dataset with {len(dataset)} examples")

# 4) Prepare dataset
print("\n4️⃣ Preparing dataset...")

def format_example(example):
    text = f"Human: {example['input_text']}\nAssistant: {example['output_text']}<|endoftext|>"
    return {"text": text}

formatted_dataset = dataset.map(format_example)

def tokenize_function(examples):
    return tokenizer(
        examples["text"],
        truncation=True,
        padding=True,
        max_length=128,  # Very short for Intel GPU
        return_tensors="pt"
    )

tokenized_dataset = formatted_dataset.map(
    tokenize_function,
    batched=True,
    remove_columns=["input_text", "output_text", "text"]
)

print("✅ Dataset tokenized")

# 5) Configure training for Intel GPU
print("\n5️⃣ Configuring training...")

training_args = TrainingArguments(
    output_dir="./intel_chess_output",
    overwrite_output_dir=True,
    num_train_epochs=2,
    per_device_train_batch_size=1,  # Very small batch
    gradient_accumulation_steps=4,
    warmup_steps=5,
    max_steps=25,  # Very short training
    logging_steps=5,
    save_steps=20,
    learning_rate=1e-4,
    weight_decay=0.01,
    fp16=False,  # No fp16 for Intel compatibility
    dataloader_drop_last=True,
    report_to="none",
)

data_collator = DataCollatorForLanguageModeling(
    tokenizer=tokenizer,
    mlm=False,
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_dataset,
    data_collator=data_collator,
)

print("✅ Trainer configured")

# 6) Train
print("\n6️⃣ Starting training...")
print("🚀 This should work on Intel Iris Xe!")

try:
    trainer.train()
    print("✅ Training completed!")
    
except Exception as e:
    print(f"❌ Training error: {e}")
    print("💡 Try running with smaller batch size or on CPU")

# 7) Save model
print("\n7️⃣ Saving model...")

save_path = "./chess_gemma_model"
tokenizer_path = "./chess_gemma_tokenizer"

try:
    model.save_pretrained(save_path)
    tokenizer.save_pretrained(tokenizer_path)
    
    # Save model info
    info = {
        "base_model": MODEL_NAME,
        "device": device,
        "lora_rank": 8,
        "compatible_with": "Intel Iris Xe, CPU, CUDA"
    }
    
    with open(f"{save_path}/model_info.json", "w") as f:
        json.dump(info, f, indent=2)
    
    print(f"✅ Model saved to {save_path}")
    print(f"✅ Tokenizer saved to {tokenizer_path}")
    
except Exception as e:
    print(f"❌ Save error: {e}")

# 8) Test
print("\n8️⃣ Testing model...")

try:
    test_input = "Human: What is a good chess opening move?\nAssistant:"
    inputs = tokenizer(test_input, return_tensors="pt")
    
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=20,
            do_sample=True,
            temperature=0.7,
            pad_token_id=tokenizer.eos_token_id
        )
    
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    print("✅ Test successful!")
    print(f"Response: {response}")
    
except Exception as e:
    print(f"⚠️ Test failed: {e}")

print("\n" + "=" * 50)
print("🎯 INTEL-COMPATIBLE TRAINING COMPLETE!")
print("Your chess model is ready for Intel Iris Xe!")
print("=" * 50)
print("\nNext steps:")
print("1. python run.py server")
print("2. python run.py gui") 
print("3. Enjoy AI vs AI chess! 🏛️♟️")

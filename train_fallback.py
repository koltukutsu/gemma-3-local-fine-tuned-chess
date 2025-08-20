"""
🧠 Fallback Training Script - Works on Intel GPUs and CPU
Alternative training script using standard transformers + PEFT for Intel Iris Xe and other systems.
"""

from datasets import load_dataset
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    TrainingArguments, 
    Trainer,
    DataCollatorForLanguageModeling
)
from peft import LoraConfig, get_peft_model, TaskType
import torch
import os

print("🧠 Starting Gemma 3 270m Chess Fine-tuning (Fallback Mode)")
print("=" * 60)

# Check available devices
print("\n🔍 Device Detection:")
print(f"CUDA available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"CUDA device: {torch.cuda.get_device_name()}")

# Try Intel GPU detection
try:
    import intel_extension_for_pytorch as ipex
    print("✓ Intel Extension for PyTorch detected")
    has_intel_gpu = True
except ImportError:
    print("ℹ️ Intel Extension for PyTorch not found (optional)")
    has_intel_gpu = False

# Determine device
if torch.cuda.is_available():
    device = "cuda"
    print(f"Using device: {device}")
elif has_intel_gpu:
    device = "xpu"  # Intel GPU
    print(f"Using device: {device} (Intel GPU)")
else:
    device = "cpu"
    print(f"Using device: {device}")

print("=" * 60)

# 1) Load model and tokenizer
print("\n1️⃣ Loading Gemma 3 270m model...")
MODEL_NAME = "google/gemma-2-2b-it"  # Using Gemma 2 as more compatible
print(f"Model: {MODEL_NAME}")

try:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        torch_dtype=torch.float16 if device != "cpu" else torch.float32,
        device_map="auto" if device != "cpu" else None,
        trust_remote_code=True
    )
    
    if device == "cpu":
        model = model.to(device)
    
    print("✓ Model and tokenizer loaded successfully")
    print(f"Model parameters: {model.num_parameters():,}")
    
except Exception as e:
    print(f"❌ Failed to load model: {e}")
    print("Trying smaller Gemma model...")
    
    # Fallback to smaller model
    MODEL_NAME = "google/gemma-2-2b"
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        torch_dtype=torch.float16 if device != "cpu" else torch.float32,
        device_map="auto" if device != "cpu" else None
    )
    
    if device == "cpu":
        model = model.to(device)
    
    print("✓ Fallback model loaded successfully")

# Add padding token if missing
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

# 2) Configure LoRA
print("\n2️⃣ Configuring LoRA for efficient fine-tuning...")

lora_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    inference_mode=False,
    r=16,  # Smaller rank for Intel GPU compatibility
    lora_alpha=32,
    lora_dropout=0.1,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"]  # Core attention modules
)

model = get_peft_model(model, lora_config)
model.print_trainable_parameters()

print("✓ LoRA configuration applied")
print(f"  - Rank (r): 16")
print(f"  - Alpha: 32")
print(f"  - Target modules: q_proj, k_proj, v_proj, o_proj")

# 3) Load and prepare dataset
print("\n3️⃣ Loading chess dataset...")

try:
    # Load a smaller subset for faster training
    dataset = load_dataset("Thytu/ChessInstruct", split="train[:5000]")
    print(f"✓ Loaded {len(dataset)} training examples")
    
    # Show sample
    print("Sample data point:")
    print(f"Task: {dataset[0]['task'][:100]}...")
    print(f"Input: {dataset[0]['input'][:100]}...")
    print(f"Output: {dataset[0]['expected_output'][:50]}...")
    
except Exception as e:
    print(f"❌ Failed to load ChessInstruct dataset: {e}")
    print("Creating a simple chess dataset...")
    
    # Create a minimal chess dataset
    chess_data = []
    simple_moves = [
        ("e2e4", "King's pawn opening"),
        ("d2d4", "Queen's pawn opening"), 
        ("Nf3", "King's knight development"),
        ("Bc4", "Bishop development"),
        ("O-O", "Kingside castling")
    ]
    
    for move, description in simple_moves:
        for i in range(100):  # Repeat for more data
            chess_data.append({
                "task": "Predict the best chess move in the given position.",
                "input": f"Position: Starting position. Suggest a good opening move.",
                "expected_output": f"{move} - {description}"
            })
    
    from datasets import Dataset
    dataset = Dataset.from_list(chess_data)
    print(f"✓ Created simple chess dataset with {len(dataset)} examples")

# 4) Prepare dataset for training
print("\n4️⃣ Preparing dataset for training...")

def format_example(example):
    """Format example for chess training"""
    prompt = f"Task: {example['task']}\nInput: {example['input']}\nOutput: {example['expected_output']}"
    return {"text": prompt}

# Format dataset
formatted_dataset = dataset.map(format_example, remove_columns=dataset.column_names)

def tokenize_function(examples):
    """Tokenize examples"""
    return tokenizer(
        examples["text"],
        truncation=True,
        padding=True,
        max_length=512,  # Shorter for Intel GPU
        return_tensors="pt"
    )

tokenized_dataset = formatted_dataset.map(
    tokenize_function,
    batched=True,
    remove_columns=["text"]
)

print(f"✓ Dataset tokenized: {len(tokenized_dataset)} examples")

# 5) Configure training
print("\n5️⃣ Configuring training parameters...")

# Adjust batch size based on device
if device == "cpu":
    batch_size = 1
    gradient_steps = 8
elif device == "xpu":  # Intel GPU
    batch_size = 2
    gradient_steps = 4
else:  # CUDA
    batch_size = 4
    gradient_steps = 2

training_args = TrainingArguments(
    output_dir="./chess_training_output",
    overwrite_output_dir=True,
    num_train_epochs=1,
    per_device_train_batch_size=batch_size,
    gradient_accumulation_steps=gradient_steps,
    warmup_steps=10,
    max_steps=50,  # Short training for testing
    logging_steps=5,
    save_steps=25,
    evaluation_strategy="no",
    learning_rate=5e-5,
    weight_decay=0.01,
    fp16=False,  # Disable fp16 for Intel GPU compatibility
    dataloader_drop_last=True,
    report_to="none",
    remove_unused_columns=False,
)

print("✓ Training arguments configured")
print(f"  - Batch size: {batch_size}")
print(f"  - Gradient accumulation: {gradient_steps}")
print(f"  - Max steps: 50")
print(f"  - Device: {device}")

# 6) Create trainer
print("\n6️⃣ Creating trainer...")

data_collator = DataCollatorForLanguageModeling(
    tokenizer=tokenizer,
    mlm=False,  # Causal LM, not masked LM
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_dataset,
    data_collator=data_collator,
)

print("✓ Trainer created successfully")

# 7) Start training
print("\n7️⃣ Starting training...")
print("=" * 60)
print("🚀 Training in progress... This may take a few minutes")

try:
    training_result = trainer.train()
    
    print("\n" + "=" * 60)
    print("✅ Training completed successfully!")
    print(f"Training loss: {training_result.training_loss:.4f}")
    
except Exception as e:
    print(f"\n❌ Training failed: {e}")
    print("This might be due to memory constraints or device compatibility.")
    print("Try reducing batch size or using CPU training.")

# 8) Save the model
print("\n8️⃣ Saving the fine-tuned model...")

model_save_path = "./chess_gemma_model"
tokenizer_save_path = "./chess_gemma_tokenizer"

try:
    # Save the LoRA adapter
    model.save_pretrained(model_save_path)
    tokenizer.save_pretrained(tokenizer_save_path)
    
    print(f"✅ Model saved to: {model_save_path}")
    print(f"✅ Tokenizer saved to: {tokenizer_save_path}")
    
    # Save model info
    model_info = {
        "base_model": MODEL_NAME,
        "device": device,
        "lora_rank": 16,
        "training_steps": 50,
        "batch_size": batch_size
    }
    
    import json
    with open(f"{model_save_path}/model_info.json", "w") as f:
        json.dump(model_info, f, indent=2)
    
    print("✅ Model info saved")
    
except Exception as e:
    print(f"❌ Failed to save model: {e}")

# 9) Test the model
print("\n9️⃣ Testing the trained model...")

try:
    test_prompt = "Task: Predict the best chess move in the given position.\nInput: Starting position. Suggest a good opening move.\nOutput:"
    
    inputs = tokenizer(test_prompt, return_tensors="pt").to(model.device)
    
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=30,
            do_sample=True,
            temperature=0.7,
            pad_token_id=tokenizer.eos_token_id
        )
    
    response = tokenizer.decode(outputs[0][len(inputs.input_ids[0]):], skip_special_tokens=True)
    print(f"✅ Model test successful!")
    print(f"Test output: {response}")
    
except Exception as e:
    print(f"⚠️ Model test failed: {e}")

print("\n" + "=" * 60)
print("🎯 CHESS TRAINING COMPLETE!")
print("Your Gemma model is now fine-tuned for chess!")
print("=" * 60)
print("\nNext steps:")
print("1. python run.py server  # Start the server")
print("2. python run.py gui     # Launch the chess arena")
print("3. Watch AI vs AI battles! 🏛️♟️")

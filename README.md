# 🏛️ My AI Chess Arena - Local Gemma 3 Fine-Tuned

![Chess Arena Screenshot](./assets/ss.png)

## What I Built

I created a local AI chess arena where two fine-tuned Gemma 3 models battle each other. Everything runs on my machine - no cloud required. The AI learns chess through fine-tuning, then plays beautiful games with a professional GUI.

## Features

- **🧠 Local AI Training** - I fine-tune Gemma 3 on chess data using LoRA
- **⚡ Intel GPU Compatible** - Works perfectly on my Intel Iris Xe
- **🎮 Beautiful GUI** - Professional chess board with SVG-based pieces
- **🤖 AI vs AI Battles** - Watch two AI minds play chess in real-time

## Quick Start

```bash
# 1. Setup
git clone <repo-url>
cd gemma-3-local-fine-tuned-chess
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# 2. Train the AI
python run.py train

# 3. Start the arena
python run.py server    # Terminal 1
python run.py gui       # Terminal 2
```

## How It Works

1. **Training** - I fine-tune Gemma 3 270m on chess instruction data
2. **Server** - FastAPI serves the trained model for move prediction
3. **GUI** - Pygame displays the chess board with beautiful pieces
4. **Battle** - Two AI instances play against each other

## Project Structure

```
├── train*.py           # AI training scripts (auto-detects hardware)
├── server_simple.py    # FastAPI inference server
├── gui_beautiful.py    # Professional chess GUI
├── run.py             # Unified launcher
├── pieces/            # Beautiful SVG chess pieces
└── requirements.txt   # Dependencies
```

## Controls

- **Auto Play** - Watch AI vs AI battles
- **Speed +/-** - Adjust thinking time
- **SPACE** - Toggle auto-play
- **N** - New game

## Why I Built This

I wanted to explore local AI capabilities and see how language models can master chess. The result is a complete system that trains, serves, and visualizes AI chess battles - all running locally on consumer hardware.

**Perfect for Intel Iris Xe and other integrated graphics!**

---

*Watch AI minds battle for chess supremacy* ♟️✨
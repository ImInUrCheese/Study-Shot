# Study Shot
Study Shot is a Python application that monitors your screen activity, uses a vision-language model to classify whether you're studying, and triggers a Nerf gun via a microcontroller when you start slacking. It runs locally on your PC, captures all attached monitors, and sends classification results over USB serial to an embedded device that handles the physical actuation.

## Status

| Component | Status |
|---|---|
| Screen capture (Python) | Working |
| VLM classification (Python) | Working |
| Multi-monitor support | Working |
| Threaded producer-consumer pipeline | Working |
| USB serial output | Designed, not implemented |
| Microcontroller firmware | Not started |
| Nerf gun trigger mechanism | Not built |

The Python pipeline is functional end-to-end. The hardware side is the next phase of the project.

## Setup

### 1. Clone and create a virtual environment

```bash
git clone https://github.com/YOUR_USERNAME/studyshot.git
cd studyshot
uv venv --python 3.11 .venv
source .venv/bin/activate    # macOS/Linux
# or: .venv\Scripts\activate   on Windows
```

### 2. Install dependencies

```bash
pip install moondream mss pillow python-dotenv
```

### 3. Configure API key

Create a `.env` file in the project root:

```
md=your_moondream_api_key_here
```

Get a key from [Moondream's site](https://moondream.ai/).

### 4. Run

```bash
python studyshot.py
```
# Eddie AI Chat

A modern desktop AI chat application built with PyQt6, providing a sleek ChatGPT-style interface for conversing with AI models via OpenRouter.

![Eddie AI Chat](AppIcon.svg)

## Core Features

- **AI-Powered Conversations** - Chat with AI models powered by OpenRouter's API
- **Multiple Chat Sessions** - Create, switch between, rename, and delete separate conversation threads
- **Markdown Rendering** - AI responses support headings, code blocks with syntax hints, bold, italic, lists, and more
- **Chat Export** - Save any conversation as a `.txt` file
- **Theming** - Choose between Default, Dark, and Light themes with live switching
- **Getting Started Tutorial** - Built-in 7-step guide to help you get started
- **Persistent Sessions** - All chats and settings are saved automatically between sessions

## How It Works

Eddie is a desktop GUI application built on PyQt6 with a signal/slot-based threading model:

1. **User Input** - Type a message in the input area and press Enter or click Send
2. **Message Processing** - Your message is saved and the conversation history is passed to a background worker
3. **AI Worker** - A `QThread` makes a POST request to the OpenRouter API with your conversation history
4. **Response Display** - The AI response is received, saved, and rendered as a markdown-formatted chat bubble
5. **Loading Indicator** - An animated "Thinking..." indicator shows while waiting for a response

### Architecture

```
Eddie/
├── main.py                      # Main application window
├── widgets/                     # UI components
│   ├── chat_bubble.py           # Message bubbles with markdown support
│   ├── chat_sidebar.py          # Left sidebar with chat list
│   ├── input_area.py            # Text input and send button
│   ├── header.py                # Top header bar
│   ├── start_screen.py          # Welcome screen
│   ├── loading_indicator.py     # Animated loading indicator
│   ├── settings_dialog.py       # Theme and API key settings
│   ├── api_key_dialog.py        # Startup API key prompt
│   └── tutorial_dialog.py       # Getting started tutorial
├── workers/
│   └── ai_worker.py             # Background thread for API calls
└── utils/
    ├── chat_manager.py          # Chat CRUD and JSON persistence
    ├── settings_manager.py      # Settings persistence
    └── markdown_converter.py    # Markdown-to-HTML converter
```

## Installation

### Prerequisites

- **Python 3.8+**
- **pip** (Python package manager)

### Step 1: Install Dependencies

```bash
pip install PyQt6 requests
```

### Step 2: Get an OpenRouter API Key

1. Visit [OpenRouter](https://openrouter.ai/)
2. Create an account or sign in
3. Navigate to your account settings to generate an API key
4. Copy your API key

### Step 3: Run Eddie

```bash
python main.py
```

On first launch, you will be prompted to enter your OpenRouter API key. Once provided, the key is saved and you can start chatting.

## Customizability

### Themes

Eddie comes with three built-in themes:

- **Default** - A dark theme with `#1E1E1E` background
- **Dark** - A deeper dark theme with `#18181B` sidebar
- **Light** - A clean light theme with `#F9FAFB` background

Switch themes anytime via **Menu > Settings > Theme**. Your preference is saved automatically.

### Model Configuration

By default, Eddie uses the `nvidia/nemotron-3-super-120b-a12b:free` model via OpenRouter's free tier. To use a different model, edit the `model` variable in `workers/ai_worker.py`.

### Appearance

Color accents, bubble styles, and UI dimensions can be customized by modifying the theme dictionaries in the respective widget files. The accent color throughout the app is blue (`#3B82F6`).

## OpenRouter Integration

Eddie connects to AI models through [OpenRouter](https://openrouter.ai/), a unified API that provides access to multiple AI models from different providers.

- **API Endpoint**: `https://openrouter.ai/api/v1/chat/completions`
- **Authentication**: Bearer token (your API key)
- **Default Model**: `nvidia/nemotron-3-super-120b-a12b:free` (free tier)
- **Request Timeout**: 60 seconds

OpenRouter handles model routing, rate limiting, and provides a single API key for accessing many different AI models. You can browse available models at [openrouter.ai/models](https://openrouter.ai/models).

## Data Storage

- **Chats**: Stored in `~/.edduai_chats.json`
- **Settings**: Stored in `~/.edduai_settings.json`

Both files use JSON serialization with UUID-based chat IDs.

## Building a Standalone Executable

Eddie includes `resource_path()` support for PyInstaller, allowing you to package the app as a standalone binary:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name Eddie --icon=AppIcon.svg main.py
```

## License

This project is part of the EdyouOS ecosystem.

# 🎵 Lyrics Viewer

A Python-based lyrics visualizer that displays synchronized lyrics with colorful animations and typing effects while playing audio. Features both terminal and GUI versions with special support for Khmer text.

## ✨ Features

- **Dual Interface**: Terminal-based and GUI versions
- **Synchronized Lyrics**: Real-time lyrics display with precise timing
- **Visual Effects**: 
  - Typing animation effects
  - Colorful audio visualizer
  - Dynamic color changes based on time
  - Real-time audio waveform display
- **Multi-language Support**: Special support for Khmer text with fallback romanization
- **Audio Format Support**: MP3, WAV, FLAC, OGG, M4A
- **Interactive Controls**: Play, pause, stop, and seek functionality
- **Cross-platform**: Works on Windows, Linux, and macOS

## 🎯 Current Songs

- **"I Wanna Be Yours"** by Arctic Monkeys (English)
- **"គន់មើលទៅមេឃ"** (Khmer song)

## 📁 Project Structure

```
Lyrics_view/
├── lyrics_gui.py          # GUI version with tkinter
├── Lyrics.py              # Terminal version
├── sample.lrc             # English lyrics (Arctic Monkeys)
├── your.lrc               # Khmer lyrics
├── your.mp3               # Audio file
├── គន់មើលទៅមេឃ.mp3      # Khmer audio file
├── run_khmer_lyrics.bat   # Windows batch file
└── README.md              # This file
```

## 🚀 Quick Start

### Option 1: GUI Version (Recommended)
```bash
python lyrics_gui.py
```

### Option 2: Terminal Version
```bash
python Lyrics.py
```

### Option 3: Windows Batch File
```bash
run_khmer_lyrics.bat
```

## 📋 Installation

### Prerequisites

#### Windows
```bash
# Install Python packages
pip install sounddevice soundfile numpy

# Install FFmpeg for audio processing
winget install ffmpeg

# Convert MP3 to WAV (optional, for better quality)
ffmpeg -i SongName.mp3 -ar 44100 -ac 1 SongName.wav
```

#### Linux (Ubuntu/Debian)
```bash
# Create virtual environment
sudo apt install python3-venv
python3 -m venv venv
source venv/bin/activate

# Install Python packages
pip install sounddevice soundfile numpy

# Install FFmpeg
sudo apt install ffmpeg

# Convert MP3 to WAV (optional)
ffmpeg -i SongName.mp3 -ar 44100 -ac 1 SongName.wav
```

#### macOS
```bash
# Install using Homebrew
brew install python3 ffmpeg

# Install Python packages
pip3 install sounddevice soundfile numpy

# Convert MP3 to WAV (optional)
ffmpeg -i SongName.mp3 -ar 44100 -ac 1 SongName.wav
```

## 🎵 Usage

### GUI Version (`lyrics_gui.py`)

1. **Load Audio**: Click to select audio file (MP3, WAV, FLAC, OGG, M4A)
2. **Load Lyrics**: Click to select LRC lyrics file
3. **Play**: Click the play button to start synchronized playback
4. **Controls**:
   - ▶️ Play/Pause
   - ⏹️ Stop
   - Click progress bar to seek

### Terminal Version (`Lyrics.py`)

1. **Configure Files**: Edit the `filename` and `lyricsfile` variables
2. **Run**: Execute the script
3. **Controls**: Press `Ctrl+C` to stop

### LRC File Format

Create `.lrc` files with this format:
```
[0:04.00]Let me be your 'leccy meter
[0:07.00]An' I'll never run out
[0:10.00]Let me be the portable heater
[0:14.00]That you'll get cold without
```

## 🇰🇭 Khmer Text Support

The application includes special support for Khmer text:

- **Font Detection**: Automatically detects Khmer-compatible fonts
- **Fallback Romanization**: Shows romanized text if Khmer fonts aren't available
- **Unicode Handling**: Proper UTF-8 encoding support
- **Terminal Compatibility**: Works with Windows Terminal, PowerShell, and Linux terminals

### Khmer Font Requirements

**Recommended Fonts:**
- Khmer OS
- Noto Sans Khmer
- Khmer UI
- Arial Unicode MS

**Terminal Setup:**
- Use Windows Terminal (recommended)
- Set console to UTF-8: `chcp 65001`
- Install Khmer fonts on your system

## 🎨 Features in Detail

### Visual Effects
- **Typing Animation**: Lyrics appear character by character
- **Color Cycling**: Dynamic color changes based on playback time
- **Audio Visualizer**: Real-time waveform and frequency bars
- **Smooth Transitions**: Animated progress and smooth scrolling

### Audio Processing
- **Real-time Playback**: Low-latency audio streaming
- **Multiple Formats**: Support for common audio formats
- **Quality Conversion**: Optional WAV conversion for better performance
- **Mono/Stereo**: Automatic handling of different channel configurations

### Synchronization
- **Precise Timing**: Frame-accurate lyrics synchronization
- **Seek Support**: Click to jump to any position
- **Progress Tracking**: Visual progress bar with time display
- **Multiple Lyrics**: Support for previous/current/next lyric display

## 🔧 Configuration

### File Configuration
Edit these variables in the Python files:
```python
filename = "your.mp3"      # Audio file path
lyricsfile = "your.lrc"    # Lyrics file path
```

### Audio Settings
- **Sample Rate**: 44100 Hz (recommended)
- **Channels**: Mono (converted automatically)
- **Format**: Float32 for processing

## 🐛 Troubleshooting

### Common Issues

**Audio not playing:**
- Check if audio file exists and is readable
- Verify audio format is supported
- Try converting to WAV format

**Lyrics not displaying:**
- Check LRC file format
- Ensure timestamps are correct
- Verify file encoding is UTF-8

**Khmer text not showing:**
- Install Khmer fonts
- Use Windows Terminal
- Set console to UTF-8 (`chcp 65001`)

**Performance issues:**
- Convert MP3 to WAV
- Close other audio applications
- Use mono audio files

### Error Messages

- `❌ Audio file not found`: Check file path and existence
- `❌ Lyrics file not found`: Verify LRC file exists
- `⚠️ Khmer display test: FAILED`: Install Khmer fonts
- `Audio playback error`: Check audio device and file format

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source. Feel free to use and modify as needed.

## 🙏 Acknowledgments

- **sounddevice**: For real-time audio playback
- **soundfile**: For audio file reading
- **numpy**: For numerical processing
- **tkinter**: For GUI interface
- **FFmpeg**: For audio format conversion

---

**Enjoy your synchronized lyrics experience! 🎵✨**
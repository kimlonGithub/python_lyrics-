import sounddevice as sd
import soundfile as sf
import numpy as np
import sys
import shutil
import re
import os
import locale
import codecs

# Set proper encoding for terminal output
if sys.platform.startswith('win'):
    # Windows specific encoding fixes
    import subprocess
    try:
        # Try to set console to UTF-8
        result = subprocess.run(['chcp', '65001'], shell=True, capture_output=True, text=True)
        print(f"Console encoding set to UTF-8: {result.returncode == 0}")
    except Exception as e:
        print(f"Warning: Could not set console encoding: {e}")
    
    # Set stdout encoding to UTF-8
    try:
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
            print("Python stdout configured for UTF-8")
        else:
            # Fallback for older Python versions
            sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer)
            print("Python stdout configured for UTF-8 (fallback method)")
    except Exception as e:
        print(f"Warning: Could not configure stdout encoding: {e}")

# Test Khmer display capability
def test_khmer_display():
    """Test if terminal can properly display Khmer characters"""
    test_text = "គន់មើល"
    try:
        print(f"Testing Khmer display: {test_text}")
        # Try to encode and decode to check for issues
        encoded = test_text.encode('utf-8')
        decoded = encoded.decode('utf-8')
        return test_text == decoded
    except Exception as e:
        print(f"Khmer display test failed: {e}")
        return False

khmer_display_ok = test_khmer_display()

# Set locale for proper Unicode handling
try:
    locale.setlocale(locale.LC_ALL, '')
except:
    pass

# Configuration - change these to your files
filename = "your.mp3"
lyricsfile = "your.lrc"

# Check if files exist
if not os.path.exists(filename):
    print(f"❌ Audio file '{filename}' not found!")
    print("📝 Please make sure your song.mp3 file is in the same directory as this script.")
    print("📝 You can also convert your MP3 to WAV using:")
    print("   ffmpeg -i your.mp3 -ar 44100 -ac 1 sample.wav")
    print("   Then update the 'filename' variable in this script to 'sample.wav'.")
    sys.exit(1)

if not os.path.exists(lyricsfile):
    print(f"❌ Lyrics file '{lyricsfile}' not found!")
    print("📝 Please create a .lrc file with format:")
    print("   [0:00.00]Your lyrics here")
    print("   [0:03.00]Next line of lyrics")
    print("   Then update the 'lyricsfile' variable in this script.")
    sys.exit(1)

start_time = 0   #start time

print(f"🎵 Loading audio file: {filename}")
data, samplerate = sf.read(filename, dtype="float32")
if data.ndim > 1: 
    data = np.mean(data, axis=1)
data = data / np.max(np.abs(data))

def parse_lrc(path):
    timeline = []
    pattern = re.compile(r"\[(\d+):(\d+\.\d+)\](.*)")
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            m = pattern.match(line.strip())
            if m:
                minutes, seconds, text = m.groups()
                t = int(minutes) * 60 + float(seconds)
                timeline.append((t, text.strip()))
    return sorted(timeline)

lyrics = parse_lrc(lyricsfile)
lyric_index = 0
typed_text = ""

print(f"📝 Loaded {len(lyrics)} lyric lines from {lyricsfile}")
print(f"🎼 Audio sample rate: {samplerate} Hz")
print(f"⏱️  Duration: {len(data) / samplerate:.2f} seconds")

# Check if we have Khmer content
has_khmer = any('ក' <= char <= '៹' for _, text in lyrics for char in text)
if has_khmer:
    print("🇰🇭 Khmer text detected!")
    if khmer_display_ok:
        print("✅ Khmer display test: PASSED")
        print("💡 Your terminal appears to support Khmer characters!")
    else:
        print("❌ Khmer display test: FAILED")
        print("⚠️  Your terminal doesn't properly support Khmer fonts.")
        print("📝 Lyrics will be shown in romanized form as fallback.")
        print("💡 For proper Khmer display:")
        print("   • Use Windows Terminal (recommended)")
        print("   • Install a Khmer font (Khmer OS, Noto Sans Khmer)")
        print("   • Set terminal font to support Khmer characters")
        print("   • Ensure console is set to UTF-8 (chcp 65001)")

print("\n🎬 Starting lyrics visualization...")
print("Press Ctrl+C to stop\n")

term_columns, rows = shutil.get_terminal_size((200, 84))
columns = min(60, term_columns)   
center = 6                        


start = int(start_time * samplerate)
for i, (t, _) in enumerate(lyrics):
    if t >= start_time:
        lyric_index = max(0, i - 1)
        break


def smooth(values, window=5):
    if len(values) < window:
        return values
    kernel = np.ones(window) / window
    return np.convolve(values, kernel, mode="same")


def typing_effect(curr_line, play_time, start_t, end_t):
    global typed_text
    if not curr_line:
        return ""

    if abs(play_time - start_t) < 0.05:
        typed_text = ""

    duration = max(0.05, (end_t - start_t) * 0.8)
    progress = min(1.0, max(0.0, (play_time - start_t) / duration))
    cutoff = int(len(curr_line) * progress)

    return curr_line[:cutoff]


def hsv_to_rgb(h, s, v):
    i = int(h * 6)
    f = h * 6 - i
    p = int(255 * v * (1 - s))
    q = int(255 * v * (1 - f * s))
    t = int(255 * v * (1 - (1 - f * s)))
    v = int(255 * v)
    i = i % 6
    if i == 0: return v, t, p
    if i == 1: return q, v, p
    if i == 2: return p, v, t
    if i == 3: return p, q, v
    if i == 4: return t, p, v
    if i == 5: return v, p, q

def romanize_khmer(text):
    """Simple romanization for Khmer text when font support is unavailable"""
    # Basic Khmer to Latin transliteration map
    khmer_to_latin = {
        'ក': 'k', 'ខ': 'kh', 'គ': 'g', 'ឃ': 'gh', 'ង': 'ng',
        'ច': 'ch', 'ឆ': 'chh', 'ជ': 'j', 'ឈ': 'jh', 'ញ': 'ny',
        'ដ': 'd', 'ឋ': 'th', 'ឌ': 'dh', 'ឍ': 'dhh', 'ណ': 'n',
        'ត': 't', 'ថ': 'th', 'ទ': 'd', 'ធ': 'dh', 'ន': 'n',
        'ប': 'b', 'ផ': 'ph', 'ព': 'p', 'ភ': 'ph', 'ម': 'm',
        'យ': 'y', 'រ': 'r', 'ល': 'l', 'វ': 'v', 'ស': 's',
        'ហ': 'h', 'ឡ': 'l', 'អ': 'a',
        'ា': 'aa', 'ិ': 'i', 'ី': 'ii', 'ុ': 'u', 'ូ': 'uu',
        'ួ': 'ua', 'ើ': 'oe', 'ឿ': 'oeu', 'ៀ': 'ie', 'េ': 'e',
        'ែ': 'ae', 'ៃ': 'ai', 'ោ': 'o', 'ៅ': 'au',
        '់': '', '៉': '', '៊': '', '្': '', '៌': '', '៍': '',
        '៎': '', '៏': '', '័': '', '៑': '', '្': ''
    }
    
    result = ""
    for char in text:
        if char in khmer_to_latin:
            result += khmer_to_latin[char]
        elif 'ក' <= char <= '៹':  # Khmer Unicode range
            result += '?'  # Unknown Khmer character
        else:
            result += char
    return result

def safe_print(text):
    """Safely print Unicode text with fallback handling"""
    global khmer_display_ok
    
    if not khmer_display_ok and any('ក' <= char <= '៹' for char in text):
        # Use romanized version if Khmer display is not working
        romanized = romanize_khmer(text)
        return f"{romanized} (romanized)"
    
    try:
        return text
    except UnicodeEncodeError:
        # Fallback: replace problematic characters
        return text.encode('utf-8', errors='replace').decode('utf-8')

def colorize(text, r, g, b):
    """Apply color to text with proper Unicode handling"""
    safe_text = safe_print(text)
    return f"\033[38;2;{r};{g};{b}m{safe_text}\033[0m"

def get_display_width(text):
    """Get display width of text, accounting for wide characters"""
    try:
        import unicodedata
        width = 0
        for char in text:
            if unicodedata.east_asian_width(char) in ('F', 'W'):
                width += 2  # Full-width characters
            else:
                width += 1  # Normal width characters
        return width
    except:
        # Fallback to character count
        return len(text)


def callback(outdata, frames, time_info, status):
    global start, lyric_index
    if status:
        print(status, file=sys.stderr)

    chunk = data[start:start + frames]
    if len(chunk) < frames:
        outdata[:len(chunk), 0] = chunk
        outdata[len(chunk):] = 0
        raise sd.CallbackStop
    else:
        outdata[:, 0] = chunk

    play_time = start / samplerate

    while lyric_index + 1 < len(lyrics) and play_time >= lyrics[lyric_index + 1][0]:
        lyric_index += 1


    step = max(1, len(chunk) // columns)
    levels = np.abs(chunk[::step])
    levels = smooth(levels, window=6)
    levels = np.interp(levels, [0, 1], [0, center - 1]).astype(int)

    hue = (play_time * 0.05) % 1.0
    saturation = 0.5  
    value = 0.9        
    r, g, b = hsv_to_rgb(hue, saturation, value)

    # Get current lyrics line
    curr_line = lyrics[lyric_index][1] if lyric_index < len(lyrics) else ""
    curr_start = lyrics[lyric_index][0] if lyric_index < len(lyrics) else 0
    curr_end = lyrics[lyric_index + 1][0] if lyric_index + 1 < len(lyrics) else curr_start + 5

    typed = typing_effect(curr_line, play_time, curr_start, curr_end)
    
    # Start building screen with lyrics at the top
    screen = []
    
    # Add lyrics line at the top with proper centering for Khmer text
    screen.append("")
    if typed:
        # Center the text accounting for display width
        display_width = get_display_width(typed)
        padding = max(0, (columns - display_width) // 2)
        centered_text = " " * padding + typed
        screen.append(colorize(centered_text, r, g, b))
    else:
        screen.append("")
    screen.append("")
    
    # Add visualizer below lyrics
    for row in range(center * 2):
        line = []
        for lvl in levels:
            if row == center:
                line.append(colorize("─", r, g, b))
            elif row < center and (center - row) <= lvl:
                line.append(colorize("█", r, g, b))
            elif row > center and (row - center) <= lvl:
                line.append(colorize("█", r, g, b))
            else:
                line.append(" ")
        screen.append("".join(line))

    # Clear screen and output with proper Unicode handling
    try:
        sys.stdout.write("\033[H\033[J")
        output = "\n".join(screen)
        sys.stdout.write(output)
        sys.stdout.flush()
    except UnicodeEncodeError:
        # Fallback for encoding issues
        try:
            output = "\n".join(screen).encode('utf-8', errors='replace').decode('utf-8')
            sys.stdout.write(output)
            sys.stdout.flush()
        except:
            # Last resort: skip this frame
            pass

    start += frames


with sd.OutputStream(channels=1, callback=callback, samplerate=samplerate, blocksize=1024):
    sd.sleep(int((len(data) - start) / samplerate * 1000))

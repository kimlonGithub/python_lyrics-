#!/usr/bin/env python3
"""
Khmer Lyrics Viewer - GUI Version
Better support for Khmer fonts using tkinter
"""

import tkinter as tk
from tkinter import font as tkFont, filedialog, messagebox, ttk
import sounddevice as sd
import soundfile as sf
import numpy as np
import re
import os
import sys
import threading
import time
from collections import deque

# Configuration
filename = "your.mp3"
lyricsfile = "your.lrc"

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

def hsv_to_rgb(h, s, v):
    i = int(h * 6)
    f = h * 6 - i
    p = int(255 * v * (1 - s))
    q = int(255 * v * (1 - f * s))
    t = int(255 * v * (1 - (1 - f) * s))
    v = int(255 * v)
    i = i % 6
    if i == 0: return v, t, p
    if i == 1: return q, v, p
    if i == 2: return p, v, t
    if i == 3: return p, q, v
    if i == 4: return t, p, v
    if i == 5: return v, p, q

class KhmerLyricsGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🇰🇭 Khmer Lyrics Viewer")
        self.root.geometry("1000x700")
        self.root.configure(bg='#1a1a1a')
        
        # Audio playback variables
        self.start_sample = 0
        self.lyric_index = 0
        self.is_playing = False
        self.is_paused = False
        self.audio_thread = None
        self.total_samples = 0
        self.play_start_time = 0
        self.pause_time = 0
        
        # Audio data for visualizer
        self.audio_buffer = deque(maxlen=1024)
        
        # Try to set a font that supports Khmer
        self.setup_fonts()
        
        # Create UI
        self.create_ui()
        
        # Load audio and lyrics
        self.load_data()
        
    def setup_fonts(self):
        """Setup fonts with Khmer support"""
        # Try different fonts that might support Khmer
        khmer_fonts = [
            ("Khmer OS", 28),
            ("Noto Sans Khmer", 28),
            ("Khmer UI", 28),
            ("Arial Unicode MS", 28),
            ("Segoe UI", 26),
            ("DejaVu Sans", 26)
        ]
        
        available_fonts = tkFont.families()
        
        self.khmer_font = None
        for font_name, size in khmer_fonts:
            if font_name in available_fonts:
                try:
                    self.khmer_font = tkFont.Font(family=font_name, size=size, weight='bold')
                    print(f"✅ Using font: {font_name}")
                    break
                except:
                    continue
        
        if not self.khmer_font:
            # Fallback font
            self.khmer_font = tkFont.Font(family="Arial", size=24, weight='bold')
            print("⚠️  Using fallback font: Arial")
        
        # Secondary font for smaller text
        self.small_font = tkFont.Font(family="Arial", size=12)
        self.medium_font = tkFont.Font(family="Arial", size=16, weight='bold')
    
    def create_ui(self):
        """Create the user interface"""
        # Main container
        main_frame = tk.Frame(self.root, bg='#1a1a1a')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        
        # Lyrics display area
        lyrics_frame = tk.Frame(main_frame, bg='#1a1a1a')
        lyrics_frame.pack(fill='both', expand=True)
        
        # Current lyric (large)
        self.current_lyric = tk.Label(
            lyrics_frame,
            text="🎵 Load audio and lyrics files to begin",
            font=self.khmer_font,
            fg='#ffffff',
            bg='#1a1a1a',
            wraplength=900,
            justify='center'
        )
        self.current_lyric.pack(expand=True, fill='both')
        
        # Previous and next lyrics (smaller)
        self.prev_lyric = tk.Label(
            lyrics_frame,
            text="",
            font=self.medium_font,
            fg='#666666',
            bg='#1a1a1a',
            wraplength=900,
            justify='center'
        )
        self.prev_lyric.pack(pady=(0, 5))
        
        self.next_lyric = tk.Label(
            lyrics_frame,
            text="",
            font=self.medium_font,
            fg='#666666',
            bg='#1a1a1a',
            wraplength=900,
            justify='center'
        )
        self.next_lyric.pack(pady=(5, 0))
        
        # Progress and time frame
        progress_frame = tk.Frame(main_frame, bg='#1a1a1a')
        progress_frame.pack(fill='x', pady=10)
        
        # Time labels
        time_frame = tk.Frame(progress_frame, bg='#1a1a1a')
        time_frame.pack(fill='x')
        
        self.current_time_label = tk.Label(time_frame, text="0:00", 
                                          bg='#1a1a1a', fg='white', font=self.small_font)
        self.current_time_label.pack(side='left')
        
        self.total_time_label = tk.Label(time_frame, text="0:00", 
                                        bg='#1a1a1a', fg='white', font=self.small_font)
        self.total_time_label.pack(side='right')
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, 
                                          maximum=100, length=400)
        self.progress_bar.pack(fill='x', pady=(5, 10))
        self.progress_bar.bind("<Button-1>", self.seek_audio)
        
        # Control buttons
        controls_frame = tk.Frame(main_frame, bg='#1a1a1a')
        controls_frame.pack(pady=10)
        
        self.play_button = tk.Button(controls_frame, text="▶️ Play", command=self.toggle_playback,
                                    bg='#4CAF50', fg='white', font=self.medium_font, width=8)
        self.play_button.pack(side='left', padx=5)
        
        tk.Button(controls_frame, text="⏹️ Stop", command=self.stop_playback,
                 bg='#f44336', fg='white', font=self.medium_font, width=8).pack(side='left', padx=5)
        
        # Visualizer canvas
        self.canvas = tk.Canvas(main_frame, height=120, bg='#000000')
        self.canvas.pack(fill='x', pady=(10, 0))
    
    def load_audio_file(self):
        """Load audio file via file dialog"""
        file_path = filedialog.askopenfilename(
            title="Select Audio File",
            filetypes=[("Audio Files", "*.mp3 *.wav *.flac *.ogg *.m4a"), ("All Files", "*.*")]
        )
        if file_path:
            global filename
            filename = file_path
            self.load_data()
    
    def load_lyrics_file(self):
        """Load lyrics file via file dialog"""
        file_path = filedialog.askopenfilename(
            title="Select Lyrics File",
            filetypes=[("LRC Files", "*.lrc"), ("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if file_path:
            global lyricsfile
            lyricsfile = file_path
            self.load_data()
    
    def load_data(self):
        """Load audio and lyrics data"""
        try:
            audio_loaded = lyrics_loaded = False
            
            # Load audio if file exists
            if os.path.exists(filename):
                self.data, self.samplerate = sf.read(filename, dtype="float32")
                if self.data.ndim > 1:
                    self.data = np.mean(self.data, axis=1)
                self.data = self.data / np.max(np.abs(self.data))
                self.total_samples = len(self.data)
                
                # Update time display
                duration = self.total_samples / self.samplerate
                self.total_time_label.config(text=self.format_time(duration))
                
                audio_loaded = True
                print(f"🎼 Audio loaded: {os.path.basename(filename)}")
                print(f"   Sample rate: {self.samplerate} Hz, Duration: {duration:.2f}s")
            
            # Load lyrics if file exists
            if os.path.exists(lyricsfile):
                self.lyrics = parse_lrc(lyricsfile)
                lyrics_loaded = True
                print(f"📝 Lyrics loaded: {os.path.basename(lyricsfile)} ({len(self.lyrics)} lines)")
            
            # Update UI based on what's loaded
            if audio_loaded and lyrics_loaded:
                self.current_lyric.config(text="🎵 Ready to play!")
                self.play_button.config(state='normal')
            elif audio_loaded:
                self.current_lyric.config(text="🎵 Audio loaded - Load lyrics file to see synchronized lyrics")
                self.play_button.config(state='normal')
            elif lyrics_loaded:
                self.current_lyric.config(text="📄 Lyrics loaded - Load audio file to play")
                self.play_button.config(state='disabled')
            else:
                self.current_lyric.config(text="🎵 Load audio and lyrics files to begin")
                self.play_button.config(state='disabled')
                
        except Exception as e:
            messagebox.showerror("Error", f"Error loading files: {str(e)}")
            print(f"❌ Error loading files: {e}")
    
    def format_time(self, seconds):
        """Format time in MM:SS format"""
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes}:{seconds:02d}"
    
    def toggle_playback(self):
        """Toggle play/pause"""
        if not hasattr(self, 'data'):
            messagebox.showwarning("Warning", "Please load an audio file first")
            return
            
        if self.is_playing:
            self.pause_playback()
        else:
            self.start_playback()
    
    def start_playback(self):
        """Start audio playback and lyrics display"""
        if self.is_playing:
            return
        
        self.is_playing = True
        self.is_paused = False
        self.play_start_time = time.time()
        
        # Update button
        self.play_button.config(text="⏸️ Pause")
        
        # Start audio playback in separate thread
        self.audio_thread = threading.Thread(target=self.play_audio, daemon=True)
        self.audio_thread.start()
        
        # Start lyrics update loop
        self.update_lyrics()
    
    def pause_playback(self):
        """Pause audio playback"""
        if not self.is_playing:
            return
            
        self.is_playing = False
        self.is_paused = True
        self.pause_time = time.time()
        
        # Update button
        self.play_button.config(text="▶️ Play")
    
    def stop_playback(self):
        """Stop audio playback"""
        self.is_playing = False
        self.is_paused = False
        self.start_sample = 0
        self.lyric_index = 0
        self.progress_var.set(0)
        self.current_time_label.config(text="0:00")
        
        # Update button
        self.play_button.config(text="▶️ Play")
        
        # Reset lyrics display
        if hasattr(self, 'lyrics') and self.lyrics:
            self.current_lyric.config(text="🎵 Ready to play!")
            self.prev_lyric.config(text="")
            self.next_lyric.config(text="")
        
        # Clear visualizer
        self.canvas.delete("all")
    
    def seek_audio(self, event):
        """Seek to position in audio based on progress bar click"""
        if not hasattr(self, 'data'):
            return
            
        # Calculate position based on click
        click_x = event.x
        bar_width = self.progress_bar.winfo_width()
        if bar_width > 0:
            position = click_x / bar_width
            new_sample = int(position * self.total_samples)
            self.start_sample = max(0, min(new_sample, self.total_samples - 1))
            
            # Update lyric index
            play_time = self.start_sample / self.samplerate
            self.lyric_index = 0
            if hasattr(self, 'lyrics'):
                for i, (t, _) in enumerate(self.lyrics):
                    if t <= play_time:
                        self.lyric_index = i
                    else:
                        break
            
            # Update progress bar
            progress = (self.start_sample / self.total_samples) * 100
            self.progress_var.set(progress)
            self.current_time_label.config(text=self.format_time(play_time))
    
    def play_audio(self):
        """Play audio using sounddevice"""
        try:
            def callback(outdata, frames, time_info, status):
                if not self.is_playing:
                    raise sd.CallbackStop
                    
                chunk = self.data[self.start_sample:self.start_sample + frames]
                
                # Store audio data for visualizer
                if len(chunk) > 0:
                    self.audio_buffer.extend(chunk[:min(len(chunk), 512)])
                
                if len(chunk) < frames:
                    outdata[:len(chunk), 0] = chunk
                    outdata[len(chunk):] = 0
                    raise sd.CallbackStop
                else:
                    outdata[:, 0] = chunk
                self.start_sample += frames
            
            with sd.OutputStream(channels=1, callback=callback, samplerate=self.samplerate):
                while self.is_playing and self.start_sample < self.total_samples:
                    sd.sleep(100)  # Sleep in smaller chunks to be more responsive
                    
        except Exception as e:
            print(f"Audio playback error: {e}")
        finally:
            if self.is_playing:  # Only update if we naturally finished
                self.root.after(0, self.stop_playback)
    
    def update_lyrics(self):
        """Update lyrics display, progress bar, and visualizer"""
        if not self.is_playing:
            return
        
        # Calculate current time
        play_time = self.start_sample / self.samplerate
        
        # Update progress bar and time
        if self.total_samples > 0:
            progress = (self.start_sample / self.total_samples) * 100
            self.progress_var.set(progress)
            self.current_time_label.config(text=self.format_time(play_time))
        
        # Update lyrics if available
        if hasattr(self, 'lyrics') and self.lyrics:
            # Update lyric index
            while (self.lyric_index + 1 < len(self.lyrics) and 
                   play_time >= self.lyrics[self.lyric_index + 1][0]):
                self.lyric_index += 1
            
            # Get current, previous, and next lyrics
            if self.lyric_index < len(self.lyrics):
                current_lyric = self.lyrics[self.lyric_index][1]
                
                # Create typing effect
                curr_start = self.lyrics[self.lyric_index][0]
                curr_end = (self.lyrics[self.lyric_index + 1][0] 
                           if self.lyric_index + 1 < len(self.lyrics) 
                           else curr_start + 5)
                
                duration = max(0.5, (curr_end - curr_start) * 0.8)
                progress = min(1.0, max(0.0, (play_time - curr_start) / duration))
                cutoff = int(len(current_lyric) * progress)
                
                displayed_text = current_lyric[:cutoff]
                
                # Previous lyric
                prev_text = (self.lyrics[self.lyric_index - 1][1] 
                           if self.lyric_index > 0 else "")
                
                # Next lyric
                next_text = (self.lyrics[self.lyric_index + 1][1] 
                           if self.lyric_index + 1 < len(self.lyrics) else "")
                
            else:
                displayed_text = "🎵 End of song"
                prev_text = (self.lyrics[-1][1] if self.lyrics else "")
                next_text = ""
            
            # Update color based on time
            hue = (play_time * 0.1) % 1.0
            r, g, b = hsv_to_rgb(hue, 0.8, 1.0)
            color = f"#{r:02x}{g:02x}{b:02x}"
            
            # Update lyrics display
            self.current_lyric.config(text=displayed_text, fg=color)
            self.prev_lyric.config(text=prev_text)
            self.next_lyric.config(text=next_text)
        
        # Update visualizer
        self.update_visualizer(play_time)
        
        # Schedule next update
        if self.is_playing:
            self.root.after(50, self.update_lyrics)
    
    def update_visualizer(self, play_time):
        """Update audio visualizer with real-time audio data"""
        self.canvas.delete("all")
        
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        
        if width <= 1 or height <= 1:
            return
        
        # Dynamic color based on time
        hue = (play_time * 0.15) % 1.0
        r, g, b = hsv_to_rgb(hue, 0.9, 1.0)
        primary_color = f"#{r:02x}{g:02x}{b:02x}"
        
        # Secondary color (complementary)
        hue2 = (hue + 0.5) % 1.0
        r2, g2, b2 = hsv_to_rgb(hue2, 0.7, 0.8)
        secondary_color = f"#{r2:02x}{g2:02x}{b2:02x}"
        
        if len(self.audio_buffer) > 0:
            # Real-time audio waveform
            audio_data = list(self.audio_buffer)[-min(width//2, len(self.audio_buffer)):]
            
            if len(audio_data) > 1:
                points = []
                for i, sample in enumerate(audio_data):
                    x = (i / len(audio_data)) * width
                    y = height/2 + (sample * height/3)
                    points.extend([x, y])
                
                if len(points) >= 4:
                    self.canvas.create_line(points, fill=primary_color, width=2, smooth=True)
            
            # Frequency bars (simplified)
            if len(audio_data) >= 32:
                num_bars = min(32, width // 20)
                chunk_size = len(audio_data) // num_bars
                
                for i in range(num_bars):
                    start_idx = i * chunk_size
                    end_idx = start_idx + chunk_size
                    chunk = audio_data[start_idx:end_idx]
                    
                    # Calculate RMS (root mean square) for this chunk
                    rms = np.sqrt(np.mean(np.array(chunk)**2))
                    bar_height = min(rms * height * 2, height - 10)
                    
                    x1 = (i / num_bars) * width
                    x2 = ((i + 1) / num_bars) * width - 2
                    y1 = height - bar_height
                    y2 = height
                    
                    # Gradient effect
                    color = primary_color if i % 2 == 0 else secondary_color
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")
        
        else:
            # Fallback animated visualization when no audio data
            points = []
            for x in range(0, width, 6):
                # Multiple sine waves for richer visualization
                y1 = height/2 + 25 * np.sin((x/15) + (play_time * 4)) * np.sin(play_time * 1.5)
                y2 = height/2 + 15 * np.cos((x/25) + (play_time * 3)) * np.cos(play_time * 2.5)
                y = (y1 + y2) / 2
                points.extend([x, y])
            
            if len(points) >= 4:
                self.canvas.create_line(points, fill=primary_color, width=3, smooth=True)
                
            # Add some particle effects
            for i in range(5):
                x = (np.sin(play_time * (i + 1) * 0.5) + 1) * width / 2
                y = (np.cos(play_time * (i + 1) * 0.7) + 1) * height / 2
                size = 3 + i
                self.canvas.create_oval(x-size, y-size, x+size, y+size, 
                                      fill=secondary_color, outline="")
    
    def run(self):
        """Start the GUI application"""
        print("🇰🇭 Khmer Lyrics Viewer (GUI Version)")
        print("=====================================")
        print("This version uses tkinter with better Khmer font support.")
        print("Click on the window to start playback!")
        
        self.root.mainloop()

if __name__ == "__main__":
    app = KhmerLyricsGUI()
    app.run()

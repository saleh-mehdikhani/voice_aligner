## Voice Aligner Tool
Automated audio forced-alignment using WhisperX. This tool matches a custom text lyrics file against a spoken/sung audio track and outputs precise timestamps.

## 🛠️ First-Time System Setup
Run these steps once to configure your environment.
## 1. Install System Essentials

* Python: Install [Python 3.12](https://www.python.org/downloads/). Ensure you check "Add Python to PATH" during installation.
* FFmpeg (Mac): Open Terminal and run:

brew install ffmpeg

* SSL Certificates (Mac Only): Fix system secure download errors by running:

/Applications/Python\ 3.12/Install\ Certificates.command


## 2. Create and Configure Virtual Environment
Navigate to your project directory and execute:

# Create the virtual environment folder
python3.12 -m venv .venv
# Activate the environment
source .venv/bin/activate
# Install the WhisperX package
pip install whisperx

------------------------------
## 📁 Input Requirements
Place your files in a structured path (e.g., inside a raw_input folder):

   1. Audio File (.wav or .mp3): Your vocal track.
   2. Lyrics File (.txt): Plain text file formatted with exactly one phrase/line per row, matching the song's phrasing layout:
   
   Build, build, build!
   I am angry
   
   
------------------------------
## 🚀 Everyday Use (How to Run Later)
Every time you open a new terminal window to use the tool, follow this process:
## 1. Activate Environment
Navigate to your project folder and run:

source .venv/bin/activate

(Your prompt will now show (.venv) on the left).
## 2. Run the Aligner Command
Execute the python script by passing the audio and lyrics paths:

python align.py raw_input/your_audio.wav raw_input/your_lyrics.txt

Optional: For tracks in other languages, append --lang [code] (e.g., --lang es for Spanish).
------------------------------
## 📄 Output Formats
The script automatically generates two files inside your input directory:

* [AudioName]_timestamps.txt: A simple, human-readable line-by-line format:

00:04,19 - 00:06,01 Build, build, build!
00:28,02 - 00:29,00 I am angry

* [AudioName]_timestamps.json: A structured database file containing precise frame and millisecond metadata values for advanced software integrations.

------------------------------
If you'd like, let me know:

* Do you want instructions added for Windows OS alternatives?
* Do you need me to add a step for exporting standard SRT subtitle files?

import argparse
import json
import os
import whisperx

def format_to_srt_style(seconds):
    if seconds is None:
        return "00:00,00"
    minutes = int(seconds // 60)
    remaining_seconds = seconds % 60
    return f"{minutes:02d}:{remaining_seconds:05.2f}".replace('.', ',')

def main():
    parser = argparse.ArgumentParser(description="Force-align an audio file with a custom lyrics text file using WhisperX.")
    parser.add_argument("audio", help="Path to the audio file (e.g., song.wav)")
    parser.add_argument("lyrics", help="Path to the lyrics text file (e.g., lyrics.txt)")
    parser.add_argument("--lang", default="en", help="Language code of the lyrics (default: en)")
    
    args = parser.parse_args()

    if not os.path.exists(args.audio):
        print(f"Error: Audio file '{args.audio}' not found.")
        return
    if not os.path.exists(args.lyrics):
        print(f"Error: Lyrics file '{args.lyrics}' not found.")
        return

    print("Reading and cleaning lyrics...")
    with open(args.lyrics, "r", encoding="utf-8") as f:
        phrase_lines = [line.strip() for line in f.readlines() if line.strip()]
    
    print(f"Processing audio track properties for '{args.audio}'...")
    audio = whisperx.load_audio(args.audio)
    
    audio_duration_seconds = len(audio) / 16000.0
    print(f"Detected exact audio duration: {audio_duration_seconds:.2f} seconds.")

    full_text = " ".join(phrase_lines)
    dummy_transcript = [{"text": full_text, "start": 0.0, "end": audio_duration_seconds}]

    print(f"Loading alignment model for language: '{args.lang}'...")
    model_a, metadata = whisperx.load_align_model(language_code=args.lang, device="cpu")
    
    print("Running forced-alignment engine...")
    alignment_result = whisperx.align(dummy_transcript, model_a, metadata, audio, "cpu", return_char_alignments=False)
    
    # DIRECTLY EXTRACTING WORDS - REMOVED ALL .get() METHODS
    all_words = []
    if isinstance(alignment_result, list):
        for segment in alignment_result:
            if isinstance(segment, dict) and "words" in segment:
                all_words.extend(segment["words"])
    elif isinstance(alignment_result, dict):
        if "word_segments" in alignment_result:
            all_words = alignment_result["word_segments"]
        elif "segments" in alignment_result and len(alignment_result["segments"]) > 0:
            if "words" in alignment_result["segments"][0]:
                all_words = alignment_result["segments"][0]["words"]

    print("Mapping word timestamps and filtering noise padding...")
    final_phrases = []
    simple_lines = []
    word_index = 0
    total_words = len(all_words)

    for line in phrase_lines:
        line_words = line.split()
        phrase_word_data = []
        
        for _ in line_words:
            if word_index < total_words:
                phrase_word_data.append(all_words[word_index])
                word_index += 1
        
        valid_timestamps = [w for w in phrase_word_data if "start" in w and "end" in w]
        
        if valid_timestamps:
            phrase_start = valid_timestamps[0]["start"]
            phrase_end = valid_timestamps[-1]["end"]
            
            # NOISE GUARD: Prevent words from swallowing preceding silence
            first_word_duration = valid_timestamps[0]["end"] - valid_timestamps[0]["start"]
            if first_word_duration > 0.8:
                phrase_start = valid_timestamps[0]["end"] - 0.35 
            
            last_word_duration = valid_timestamps[-1]["end"] - valid_timestamps[-1]["start"]
            if last_word_duration > 0.8:
                phrase_end = valid_timestamps[-1]["start"] + 0.35

            phrase_start = max(0.0, round(phrase_start, 2))
            phrase_end = min(audio_duration_seconds, round(phrase_end, 2))
            
            readable_start = format_to_srt_style(phrase_start)
            readable_end = format_to_srt_style(phrase_end)
        else:
            phrase_start = None
            phrase_end = None
            readable_start = "00:00,00"
            readable_end = "00:00,00"
            
        line_format = f"{readable_start} - {readable_end} {line}"
        simple_lines.append(line_format)
        
        final_phrases.append({
            "text": line,
            "expected_format": line_format,
            "seconds_start": phrase_start,
            "seconds_end": phrase_end
        })

    base_name, _ = os.path.splitext(args.audio)
    
    # 1. Save detailed JSON
    json_filename = f"{base_name}_timestamps.json"
    print(f"Saving detailed timestamps to '{json_filename}'...")
    output_data = {"phrases": final_phrases}
    with open(json_filename, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=4)

    # 2. Save simple text format
    txt_filename = f"{base_name}_timestamps.txt"
    print(f"Saving simple text layout to '{txt_filename}'...")
    with open(txt_filename, "w", encoding="utf-8") as f:
        f.write("\n".join(simple_lines) + "\n")

    print("Alignment complete!")

if __name__ == "__main__":
    main()

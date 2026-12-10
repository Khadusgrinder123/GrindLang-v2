# GrindLang v2 🎵

GrindLang is a tiny programming language for writing music. You write a simple `.grind` file with notes, chords, drums and loops, and GrindLang turns it into a **MIDI** file (and optionally a **WAV** file).

> **v2** is a clean rewrite of the original GrindLang. The first version got too messy, so this one is rebuilt from scratch with a proper structure: Input → Lexer → Parser → MIDI output.

---

## Example

```
tempo 120

instrument piano
play C4 1
play E4 1
chord C4 E4 G4 2
rest 1

instrument electric guitar (clean)
loop {
reps: 2
play A3 0.5
play C4 0.5
}

loop {
reps: 4
kick 0.5
hihat 0.25
hihat 0.25
snare 0.5
hihat 0.5
}
```

Run it, give the output a name, and you get a `.mid` file you can open in any MIDI player or DAW.

---

## Features

- Notes from octave 1 to 8 (`C4`, `F#3`, `A#5`, ...)
- Chords with any number of notes
- Rests
- Drums: kick, snare, hi-hat
- Loops with a repeat count
- All 128 General MIDI instruments, plus shortcuts like `piano`, `guitar`, `bass`, `strings`, `synth`
- Exports `.mid` by default, and `.wav` if you have FluidSynth set up
- Error messages for common syntax mistakes

---

## Installation

You need **Python 3.10+** (developed on 3.12).

```bash
git clone https://github.com/Khadusgrinder123/GrindLang-v2.git
cd GrindLang-v2
pip install midiutil midi2audio
```

### Optional: WAV export

To convert to `.wav` you also need:

1. **FluidSynth** installed on your system
   - Windows: download from the [FluidSynth releases](https://github.com/FluidSynth/fluidsynth/releases) and add it to PATH
   - macOS: `brew install fluid-synth`
   - Linux: `sudo apt install fluidsynth`
2. A General MIDI soundfont named **`FluidR3_GM.sf2`** placed in the folder you run GrindLang from (the project folder)

If you skip this, just answer `No` when GrindLang asks about `.wav` and you'll still get your `.mid` file.

---

## Usage

```bash
python Parser.py
```

Then:

1. Drag and drop a `.grind` file into the terminal and press Enter
2. Type a name for the output file
3. Choose whether you also want a `.wav` (`Yes` / `No`)

Your file is saved in the current folder as `<name>.mid` (and `<name>.wav` if you chose it).

Try it with the included example: `test.grind` (its results are in `test.mid` and `test.wav`).

---

## Syntax

Everything is separated by spaces/newlines. A **duration** is a number of beats (`1`, `0.5`, `0.25`, ...).

| Command | Format | What it does |
|---|---|---|
| `tempo` | `tempo <bpm>` | Sets the speed (integer BPM) |
| `instrument` | `instrument <name>` | Switches the instrument |
| `play` | `play <note> <duration>` | Plays one note |
| `chord` | `chord <note> <note> ... <duration>` | Plays several notes together |
| `rest` | `rest <duration>` | Silence |
| `kick` | `kick <duration>` | Bass drum |
| `snare` | `snare <duration>` | Snare drum |
| `hihat` | `hihat <duration>` | Hi-hat |
| `loop` | `loop {` / `reps: <n>` / ... / `}` | Repeats everything inside `n` times |

### Notes

Note name + octave (1 to 8):

```
C  C#  D  D#  E  F  F#  G  G#  A  A#  B
```

Examples: `C4` (middle C), `F#3`, `A#5`.
`E#` and `B#` are accepted as enharmonic aliases for `F` and the next octave's `C`.
Notes are case-sensitive and written with sharps (`#`) only.

### Instruments

Use any name from [`instrument.txt`](instrument.txt). It must be written **exactly** as listed (lowercase, same spaces and brackets), e.g.:

```
instrument violin
instrument electric guitar (clean)
instrument acoustic grand piano
instrument piano
```

Shortcuts: `piano`, `guitar`, `bass`, `strings`, `synth`.

### Loops

```
loop {
reps: 4
kick 0.5
snare 0.5
}
```

`reps:` must come first inside the braces and needs a positive integer.

### Chords

```
chord C4 E4 G4 2
```

Notes first, then the duration of the whole chord.

---

## How it works

```
 .grind file
     │
     ▼
 Input.py   → reads the file and asks for the output name
     │
     ▼
 Lexer.py   → splits the code into tokens, converts notes to MIDI numbers,
     │        looks up instruments and keywords
     ▼
 Parser.py  → checks the tokens, builds the music using midiutil,
     │        writes the .mid file
     ▼
 .mid  (+ optional .wav via FluidSynth)
```

### Project structure

```
GrindLang-v2/
├── Input.py          # file input + output name
├── Lexer.py          # tokenizer
├── KLUT.py           # keyword / note lookup table
├── ILUT.py           # instrument lookup table (General MIDI)
├── Parser.py         # parser + MIDI generation (run this one)
├── instrument.txt    # list of all valid instrument names
├── test.grind        # example song
├── test.mid          # example output (MIDI)
├── test.wav          # example output (WAV)
└── README.md
```

---

## Known limitations

- Single melodic track (channel 0) plus drums (channel 9)
- No nested loops
- No comments in `.grind` files yet
- Flats (`Bb`, `Eb`) are not supported, use sharps
- The lexer does not validate code, so most errors are caught later by the parser

import Lexer
from midiutil import MIDIFile
from pathlib import Path
from midi2audio import FluidSynth

tokens = Lexer.fetch()
cursor = 0

def error(errNO):
    # duration = 0
    if errNO == 0:
        raise SyntaxError("The Place is supposed to be a duration, \nbut it seems like something else is given at that place.")

    # wrong notes = 1
    if errNO == 1:
        raise SyntaxError("Note Given is Wrong.")
    
    # curly braces = 2
    if errNO == 2:
        raise SyntaxError("curly braces placement have some issue.")
    
    # instrument name (integer) = 3
    if errNO == 3:
        raise SyntaxError("Instrument Name is Given WRONG.")

    # expect type integer
    if errNO == 4:
        raise SyntaxError("expected type integer.")

def current():
    global cursor
    return tokens[cursor]

def move():
    global cursor
    cursor += 1

def movBY(mov):
    global cursor
    cursor += mov

def expect(token):
    if current() == token:
        return True
    else: return False

def checkInt(tok):
    if type(tok) == int:
        return True
    else: return False

def checkFloat(tok):
    if type(tok) == float or type(tok) == int:
        return True
    else: return False

def returnChord():
    notes = []
    move()
    while current() != "D:":
        notes.append(current())
        move()
    move()
    duration = current()
    # ([notes], duration)
    return notes, duration

def findLCB():
    global cursor
    global tokens
    a = cursor + 1
    while cursor < len(tokens):
       if tokens[cursor] == "LCB":
            cursor -= 1
            return tokens[a:cursor]
       move()
    raise SyntaxError("Unable to find opening curly brace '{'")

code = """
from midiutil import MIDIFile

mf = MIDIFile(2)
time = 0
volume = 100
start = 0     
"""

loop_reps = None
loop_start_len = None

# AST
class Tempo:
    def __init__(self, speed):
        global code
        self.speed = speed
        code += f"\nmf.addTempo(0, time, {self.speed})\n"

class Instrument:
    def __init__(self, number):
        global code
        self.number = number
        code += f"mf.addProgramChange(0, 0, time, {self.number})\n"

class Play:
    def __init__(self, note, duration):
        global code
        self.note = note
        self.duration = duration
        code += (f"mf.addNote(0, 0, {self.note}, time, {self.duration}, volume)\n"
                f"time += {self.duration}\n")

class Chord:
    def __init__(self, notes, duration):
        global code
        self.notes = notes
        self.duration = duration
        lines = "".join(f"mf.addNote(0, 0, {n}, time, {self.duration}, volume)\n" for n in self.notes)
        code += lines + f"time += {self.duration}\n"        

class Rest:
    def __init__(self, duration):
        global code
        self.duration = duration
        code += f"time += {self.duration}\n"

class Loop:
    def __init__(self, reps, start_len):
        global code
        self.reps = reps
        body = code[start_len:]        
        code = code[:start_len]          
        inner = "".join("    " + l + "\n" for l in body.splitlines())
        code += f"for _ in range({self.reps}):\n{inner}"

class Kick:
    def __init__(self, duration):
        global code
        self.duration = duration
        code += (f"mf.addNote(0, 9, 36, time, {self.duration}, volume)\n"
                 f"time += {self.duration}\n")

class Snare:
    def __init__(self, duration):
        global code
        self.duration = duration
        code += (f"mf.addNote(0, 9, 38, time, {self.duration}, volume)\n"
                 f"time += {self.duration}\n")

class HitHat:
    def __init__(self, duration):
        global code
        self.duration = duration
        code += (f"mf.addNote(0, 9, 42, time, {self.duration}, volume)\n"
                 f"time += {self.duration}\n")

name = Lexer.Input.Name()

def AfterALL():
    global code, name
    code += f"""
with open("{name}.mid", "wb") as f:
    mf.writeFile(f)
"""


while cursor < len(tokens):
    if current() == "TEMPO":
        move()
        if checkInt(current()):
            Tempo(current())
            move()
        else: raise SyntaxError(error(4))

    elif current() == "INSTRUMENT":
        move()
        if not checkInt(current()):
            error(3)
        Instrument(current())
        move()

    elif current() == "PLAY":
        move()
        if checkInt(current()):
            note = current()
            move()
            if checkFloat(current()):
                duration = current()
                Play(note, duration)
                move()
        else: raise SyntaxError(error(1))

    elif current() == "CHORD":
        chord = returnChord()
        if not chord[0] or not all(checkInt(note) for note in chord[0]):
            error(1)
        if not checkFloat(chord[1]):
            error(0)
        Chord(chord[0], chord[1])
        move()

    elif current() == "REST":
        move()
        if checkFloat(current()):
            Rest(current())
            move()
        else: raise SyntaxError(error(0))

    elif current() == "KICK":
        move()
        if checkFloat(current()):
            Kick(current())
            move()
        else: raise SyntaxError(error(0))

    elif current() == "SNARE":
        move()
        if checkFloat(current()):
            Snare(current())
            move()
        else: raise SyntaxError(error(0))

    elif current() == "HIHAT":
        move()
        if checkFloat(current()):
            HitHat(current())
            move()
        else: raise SyntaxError(error(0))

    elif current() == "LOOP":
        move()
        if not expect("LCB"):
            raise SyntaxError(error(2))
        move()
        if not expect("REPS"):
            raise SyntaxError(error(4))
        move()
        if not checkInt(current()):
            raise SyntaxError(error(4))
        if current() <= 0:
            raise SyntaxError(error(4))
        loop_reps = current()
        loop_start_len = len(code)
        move()

    elif current() == "RCB":
        if loop_reps is None:
            raise SyntaxError(error(2))
        Loop(loop_reps, loop_start_len)
        loop_reps = None
        loop_start_len = None
        move()

    else:
        move()

AfterALL()
exec(code)


print("\n\n Do you want .wav file? (default comes with .mid). Answer in only \"Yes\" or \"No\" ")
ans = input()
if ans.strip().casefold() == "yes":
    fs = FluidSynth('FluidR3_GM.sf2')
    fs.midi_to_audio(f'{name}.mid', f'{name}.wav')
    print(f"your audio file: {name}.wav")
    

elif ans.strip().casefold() == "no":
    print("process safely stopping")
else: print("process ended")


print(f"your audio file: {name}.mid")
v = input("press any key and enter to close this: ")
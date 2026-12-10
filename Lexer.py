import Input, ILUT, KLUT

code = Input.Code()
code = code.split()
cursor = 0
keyword = KLUT.fetch()
instrument = ILUT.fetch()


def Move():
    global cursor
    cursor += 1

def DetectKeyword(): 
    global keyword, code, cursor
    token = code[cursor]
    if isinstance(token, str):
        try:
            code[cursor] = int(token)
            Move()
            return
        except ValueError:
            try:
                code[cursor] = float(token)
                Move()
                return
            except ValueError:
                pass

    if code[cursor] == "instrument":
        DetectInstrument()
        return
    if code[cursor] == "chord":
        DetectChordTiming()
        return
    if code[cursor] in keyword:
        code[cursor] = keyword[code[cursor]]
    Move()

def DetectInstrument():
    global keyword, code, cursor
    code[cursor] = keyword[code[cursor]]
    Move()
    start = cursor
    parts = []
    while cursor < len(code) and code[cursor] not in keyword:
        parts.append(code[cursor])
        Move()
    name = " ".join(parts)
    code[start:cursor] = [instrument[name]]
    cursor = start + 1

def DetectChordTiming():
    global keyword, code, cursor
    code[cursor] = keyword[code[cursor]]
    Move()
    while (
        cursor < len(code)
        and code[cursor] in keyword
        and isinstance(keyword[code[cursor]], int)
    ):
        code[cursor] = keyword[code[cursor]]
        Move()
    if cursor < len(code):
        code.insert(cursor, "D:")

while cursor < len(code):
    DetectKeyword()


def fetch():
    global code
    return code
from pathlib import Path


file_path = input("Drag and drop a .grind file here, then press Enter: ").strip()
if len(file_path) >= 2 and file_path[0] == file_path[-1] and file_path[0] in {"'", '"'}:
    file_path = file_path[1:-1]

source_file = Path(file_path)
if source_file.suffix.lower() != ".grind":
    raise ValueError("The input file must have a .grind extension.")

code = source_file.read_text(encoding="utf-8")

print("\n\n\n")
print("Enter The Name Of File: ")
name = input()

def Code():
    global code
    return code

def Name():
    global name
    t = (id(object()) % 1000) / 999
    if name == "":
        name = f"default_name_{t}"
    return name
import json
import os
import re
import shutil
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

DISCORD_LINK = "https://discord.gg/CDcxQ3zhC"

FONT = {
    "8": ["###", "#.#", "###", "#.#", "###"],
    "3": ["##.", "..#", "##.", "..#", "##."],
    "1": [".#.", "##.", ".#.", ".#.", "###"],
    "E": ["###", "#..", "##.", "#..", "###"],
    "X": ["#.#", "#.#", ".#.", "#.#", "#.#"],
    "B": ["##.", "#.#", "##.", "#.#", "##."],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"],
    "I": ["###", ".#.", ".#.", ".#.", "###"],
    "L": ["#..", "#..", "#..", "#..", "###"],
    "D": ["##.", "#.#", "#.#", "#.#", "##."],
    "R": ["##.", "#.#", "##.", "#.#", "#.#"],
    " ": ["...", "...", "...", "...", "..."],
}
ROW_COLORS = [(168, 85, 247), (99, 102, 241), (34, 211, 238), (74, 222, 128), (232, 121, 249)]

def col(rgb, text):
    return f"\033[38;2;{rgb[0]};{rgb[1]};{rgb[2]}m{text}\033[0m"

def render_text(text):
    rows = []
    for r in range(5):
        line = ""
        for ch in text:
            pat = FONT.get(ch.upper(), FONT[" "])[r]
            line += "".join("██" if c == "#" else "  " for c in pat) + " "
        rows.append(line.rstrip())
    return rows

def print_banner():
    title = render_text("831 EXE BUILDER")
    width = max(len(x) for x in title) + 6
    magenta = (217, 70, 239)
    cyan = (34, 211, 238)
    print(col(magenta, "╔" + "═" * (width - 2) + "╗"))
    for i, row in enumerate(title):
        c = ROW_COLORS[i]
        pad_left = (width - 2 - len(row)) // 2
        pad_right = width - 2 - len(row) - pad_left
        print(col(c, "║") + " " * pad_left + col(c, row) + " " * pad_right + col(c, "║"))
    sub = "831 EXE BUILDER // BUILD SUITE v1.0"
    print(col(cyan, "║") + col(cyan, sub.center(width - 2)) + col(cyan, "║"))
    print(col(cyan, "╚" + "═" * (width - 2) + "╝"))
    print(col((107, 114, 128), "─" * width))
    print(col((232, 121, 249), "  Fuer mehr Tools gehe auf unseren Discord: " + DISCORD_LINK))
    print()

def pick_folder():
    print(col(ROW_COLORS[2], "  [1] ORDNER WAEHLEN"))
    print("  Enter druecken = Ordner-Dialog oeffnet sich")
    print("  oder Pfad einfuegen (z. B. C:\\Users\\Du\\MeinProjekt) und Enter")
    eingabe = input("  > ").strip().strip('"')
    if eingabe:
        return Path(eingabe)
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    pfad = filedialog.askdirectory(title="Projektordner waehlen")
    root.destroy()
    return Path(pfad) if pfad else None

def find_python():
    for name in ("py", "python", "python3"):
        p = shutil.which(name)
        if p:
            return p
    return None

def run_stream(cmd, cwd, shell=False):
    print(col((156, 163, 175), "  $ " + (cmd if shell else " ".join(str(c) for c in cmd))))
    proc = subprocess.Popen(cmd, cwd=str(cwd), shell=shell, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    for line in proc.stdout:
        print("  " + line.rstrip())
    return proc.wait()

def newest_exe(folder, must_contain=""):
    exes = [p for p in folder.rglob("*.exe") if "__pycache__" not in str(p) and "node_modules" not in str(p) and must_contain.lower() in p.name.lower()]
    if not exes:
        return None
    return max(exes, key=lambda p: p.stat().st_mtime)

def build_python(folder):
    pythons = sorted(folder.glob("*.py"))
    entry = None
    for cand in ("main.py", "app.py", "run.py", "831tool.py"):
        if (folder / cand).exists():
            entry = folder / cand
            break
    if entry is None and len(pythons) == 1:
        entry = pythons[0]
    if entry is None and pythons:
        print("  Mehrere Python-Dateien gefunden:")
        for i, p in enumerate(pythons, 1):
            print(f"    [{i}] {p.name}")
        wahl = input("  Nummer eingeben > ").strip()
        if wahl.isdigit() and 1 <= int(wahl) <= len(pythons):
            entry = pythons[int(wahl) - 1]
    if entry is None:
        print("  Keine .py Datei gefunden.")
        return None
    python = find_python()
    if not python:
        print("  Python wurde nicht gefunden. Bitte Python installieren.")
        return None
    pruef = subprocess.run([python, "-m", "PyInstaller", "--version"], capture_output=True, text=True)
    if pruef.returncode != 0:
        print("  PyInstaller fehlt – wird installiert …")
        if run_stream([python, "-m", "pip", "install", "PyInstaller"], folder) != 0:
            print("  Installation fehlgeschlagen.")
            return None
    out_dir = folder / "dist_exe"
    tmp_dir = folder / "build_tmp"
    name = re.sub(r"[^A-Za-z0-9_-]", "-", folder.name) or "App"
    cmd = [python, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile",
           "--name", name, "--distpath", str(out_dir), "--workpath", str(tmp_dir),
           "--specpath", str(tmp_dir), str(entry)]
    if run_stream(cmd, folder) != 0:
        print("  Build fehlgeschlagen.")
        return None
    exe = out_dir / f"{name}.exe"
    return exe if exe.exists() else newest_exe(out_dir)

def build_go(folder):
    go = shutil.which("go")
    if not go:
        print("  Go wurde nicht gefunden. Bitte Go installieren (https://go.dev/dl).")
        return None
    out = folder / "dist_exe" / (folder.name + ".exe")
    out.parent.mkdir(exist_ok=True)
    if run_stream([go, "build", "-o", str(out), "."], folder) != 0:
        print("  Build fehlgeschlagen.")
        return None
    return out if out.exists() else None

def build_rust(folder):
    cargo = shutil.which("cargo")
    if not cargo:
        print("  Rust/Cargo wurde nicht gefunden. Bitte Rust installieren (https://rustup.rs).")
        return None
    if run_stream([cargo, "build", "--release"], folder) != 0:
        print("  Build fehlgeschlagen.")
        return None
    text = (folder / "Cargo.toml").read_text(encoding="utf-8", errors="replace")
    m = re.search(r'(?m)^name\s*=\s*"([^"]+)"', text)
    name = m.group(1) if m else folder.name
    exe = folder / "target" / "release" / f"{name}.exe"
    return exe if exe.exists() else newest_exe(folder / "target" / "release")

def build_dotnet(folder):
    dotnet = shutil.which("dotnet")
    if not dotnet:
        print("  .NET wurde nicht gefunden.")
        return None
    projs = sorted(folder.glob("*.csproj"))
    if not projs:
        print("  Kein .csproj gefunden.")
        return None
    cmd = [dotnet, "publish", str(projs[0]), "-c", "Release", "-r", "win-x64",
           "--self-contained", "false", "-p:PublishSingleFile=true"]
    if run_stream(cmd, folder) != 0:
        print("  Build fehlgeschlagen.")
        return None
    return newest_exe(folder / "bin")

def build_cpp(folder):
    compiler = shutil.which("g++") or shutil.which("clang++") or shutil.which("c++")
    if not compiler:
        print("  Kein C++ Compiler (g++/clang++) gefunden.")
        return None
    srcs = sorted(folder.glob("*.cpp")) + sorted(folder.glob("*.cc"))
    if not srcs:
        print("  Keine .cpp Datei gefunden.")
        return None
    out_dir = folder / "dist_exe"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / (re.sub(r"[^A-Za-z0-9_-]", "-", srcs[0].stem) + ".exe")
    if run_stream([compiler, "-O2", "-o", str(out)] + [str(s) for s in srcs], folder) != 0:
        print("  Build fehlgeschlagen.")
        return None
    return out if out.exists() else None

def build_cmake(folder):
    cmake = shutil.which("cmake")
    if not cmake:
        print("  CMake wurde nicht gefunden. Bitte CMake installieren.")
        return None
    build_dir = folder / "build"
    if run_stream([cmake, "-S", str(folder), "-B", str(build_dir)], folder) != 0:
        print("  CMake Configure fehlgeschlagen.")
        return None
    if run_stream([cmake, "--build", str(build_dir), "--config", "Release"], folder) != 0:
        print("  Build fehlgeschlagen.")
        return None
    return newest_exe(build_dir)

def build_node(folder):
    npm = shutil.which("npm")
    npx = shutil.which("npx")
    if not npm and not npx:
        print("  Node.js/npm wurde nicht gefunden. Bitte Node.js installieren (https://nodejs.org).")
        return None
    try:
        data = json.loads((folder / "package.json").read_text(encoding="utf-8", errors="replace"))
    except Exception:
        data = {}
    text = (folder / "package.json").read_text(encoding="utf-8", errors="replace")
    scripts = data.get("scripts", {}) if isinstance(data, dict) else {}
    if "electron-builder" in text and npx:
        print("  Electron-App erkannt – baue mit electron-builder.")
        if run_stream([npx, "--yes", "electron-builder", "--win"], folder) != 0:
            print("  Build fehlgeschlagen.")
            return None
        for cand in ("dist", "release", "out"):
            exe = newest_exe(folder / cand) if (folder / cand).exists() else None
            if exe:
                return exe
        return newest_exe(folder)
    for script in ("dist", "package", "build"):
        if script in scripts and npm:
            print(f"  Node-Script erkannt: npm run {script}")
            if run_stream([npm, "run", script], folder) != 0:
                print("  Build fehlgeschlagen.")
                return None
            return newest_exe(folder)
    print("  Kein Electron-Builder und kein build/dist/package Script in package.json gefunden.")
    return build_manual(folder)

def build_java(folder):
    jars = []
    if (folder / "pom.xml").exists():
        print("  Java (Maven) erkannt.")
        mvn = str(folder / "mvnw.cmd") if (folder / "mvnw.cmd").exists() else shutil.which("mvn")
        if not mvn:
            print("  Maven wurde nicht gefunden (kein mvnw.cmd und kein mvn).")
            return None
        if run_stream([mvn, "package", "-DskipTests"], folder, shell=False) != 0:
            print("  Maven Build fehlgeschlagen.")
            return None
        jars = [p for p in (folder / "target").glob("*.jar") if not p.name.endswith(("-sources.jar", "-javadoc.jar", "-original.jar"))] if (folder / "target").exists() else []
    elif (folder / "build.gradle").exists() or (folder / "build.gradle.kts").exists():
        print("  Java/Kotlin (Gradle) erkannt.")
        gradle = str(folder / "gradlew.bat") if (folder / "gradlew.bat").exists() else shutil.which("gradle")
        if not gradle:
            print("  Gradle wurde nicht gefunden (kein gradlew.bat und kein gradle).")
            return None
        if run_stream([gradle, "build", "-x", "test"], folder) != 0:
            print("  Gradle Build fehlgeschlagen.")
            return None
        jars = [p for p in (folder / "build" / "libs").glob("*.jar") if not p.name.endswith(("-sources.jar", "-javadoc.jar"))] if (folder / "build" / "libs").exists() else []
    if not jars:
        print("  Kein JAR gefunden.")
        return None
    jar = jars[0]
    print(f"  JAR gebaut: {jar}")
    jpackage = shutil.which("jpackage")
    if not jpackage:
        print("  Fuer eine EXE wird jpackage (aus dem JDK) gebraucht – JAR ist fertig, EXE-Build uebersprungen.")
        return None
    name = re.sub(r"[^A-Za-z0-9_-]", "-", folder.name) or "App"
    dest = folder / "dist_exe"
    dest.mkdir(exist_ok=True)
    if run_stream([jpackage, "--type", "app-image", "--name", name, "--input", str(jar.parent), "--main-jar", jar.name, "--dest", str(dest)], folder) != 0:
        print("  jpackage EXE-Build fehlgeschlagen.")
        return None
    exe = dest / name / f"{name}.exe"
    return exe if exe.exists() else newest_exe(dest)

def build_flutter(folder):
    flutter = shutil.which("flutter")
    if not flutter:
        print("  Flutter wurde nicht gefunden. Bitte Flutter installieren.")
        return None
    if run_stream([flutter, "build", "windows", "--release"], folder) != 0:
        print("  Flutter Build fehlgeschlagen.")
        return None
    rel = folder / "build" / "windows" / "x64" / "runner" / "Release"
    exe = newest_exe(rel, folder.name) if rel.exists() else None
    if exe:
        print("  Wichtig: Die EXE braucht die DLL-Dateien im selben Ordner – kopiere den ganzen Release-Ordner weiter.")
    return exe

def build_zig(folder):
    zig = shutil.which("zig")
    if not zig:
        print("  Zig wurde nicht gefunden. Bitte Zig installieren (https://ziglang.org/download).")
        return None
    if run_stream([zig, "build"], folder) != 0:
        print("  Zig Build fehlgeschlagen.")
        return None
    out = folder / "zig-out" / "bin"
    return newest_exe(out) if out.exists() else newest_exe(folder)

def build_pascal(folder):
    fpc = shutil.which("fpc")
    if not fpc:
        print("  FreePascal (fpc) wurde nicht gefunden.")
        return None
    srcs = sorted(folder.glob("*.pas")) + sorted(folder.glob("*.pp"))
    if not srcs:
        print("  Keine .pas Datei gefunden.")
        return None
    if run_stream([fpc, srcs[0].name], folder) != 0:
        print("  Build fehlgeschlagen.")
        return None
    exe = folder / (srcs[0].stem + ".exe")
    return exe if exe.exists() else newest_exe(folder)

def build_nim(folder):
    nim = shutil.which("nim")
    if not nim:
        print("  Nim wurde nicht gefunden. Bitte Nim installieren (https://nim-lang.org/install.html).")
        return None
    srcs = sorted(folder.glob("*.nim"))
    if not srcs:
        print("  Keine .nim Datei gefunden.")
        return None
    out_dir = folder / "dist_exe"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / (re.sub(r"[^A-Za-z0-9_-]", "-", srcs[0].stem) + ".exe")
    if run_stream([nim, "c", "-o:" + str(out), str(srcs[0])], folder) != 0:
        print("  Build fehlgeschlagen.")
        return None
    return out if out.exists() else None

def build_manual(folder):
    print("  Erkannte Sprache wird nicht automatisch unterstuetzt.")
    print("  Gib deinen Build-Befehl ein, z. B.:  pyinstaller --onefile main.py")
    befehl = input("  Befehl > ").strip()
    if not befehl:
        return None
    if run_stream(befehl, folder, shell=True) != 0:
        print("  Build fehlgeschlagen.")
        return None
    exe = newest_exe(folder)
    if exe is None:
        print("  Keine .exe im Ordner gefunden. Schau im Ordner nach dem Ergebnis.")
    return exe

def detect_and_build(folder):
    if (folder / "Cargo.toml").exists():
        print("  Sprache erkannt: Rust")
        return build_rust(folder)
    if (folder / "go.mod").exists():
        print("  Sprache erkannt: Go")
        return build_go(folder)
    if list(folder.glob("*.csproj")):
        print("  Sprache erkannt: C# / .NET")
        return build_dotnet(folder)
    if (folder / "pubspec.yaml").exists():
        print("  Sprache erkannt: Flutter / Dart")
        return build_flutter(folder)
    if (folder / "build.zig").exists():
        print("  Sprache erkannt: Zig")
        return build_zig(folder)
    if (folder / "CMakeLists.txt").exists():
        print("  Sprache erkannt: C/C++ (CMake)")
        return build_cmake(folder)
    if (folder / "pom.xml").exists() or (folder / "build.gradle").exists() or (folder / "build.gradle.kts").exists():
        print("  Sprache erkannt: Java / Kotlin")
        return build_java(folder)
    if (folder / "package.json").exists():
        print("  Sprache erkannt: Node.js / Electron")
        return build_node(folder)
    if list(folder.glob("*.py")):
        print("  Sprache erkannt: Python")
        return build_python(folder)
    if list(folder.glob("*.cpp")) or list(folder.glob("*.cc")):
        print("  Sprache erkannt: C++")
        return build_cpp(folder)
    if list(folder.glob("*.pas")) or list(folder.glob("*.pp")):
        print("  Sprache erkannt: Pascal")
        return build_pascal(folder)
    if list(folder.glob("*.nim")):
        print("  Sprache erkannt: Nim")
        return build_nim(folder)
    return build_manual(folder)

def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    os.system("")
    try:
        webbrowser.open(DISCORD_LINK)
    except Exception:
        pass
    os.system("title 831 EXE BUILDER")
    while True:
        print_banner()
        folder = pick_folder()
        if folder is None:
            print("  Abgebrochen.")
            return
        if not folder.exists():
            print(f"  Ordner nicht gefunden: {folder}")
            folder = pick_folder()
            if folder is None or not folder.exists():
                print("  Abbruch.")
                return
        print()
        print(col(ROW_COLORS[2], f"  [2] BUILDEN: {folder.name}"))
        start = time.time()
        exe = detect_and_build(folder)
        dauer = round(time.time() - start, 1)
        print()
        if exe is not None and Path(exe).exists():
            print(col((74, 222, 128), "  FERTIG! Deine EXE ist gebaut:"))
            print(col((255, 255, 255), f"  {exe}"))
            print(f"  Groesse: {Path(exe).stat().st_size / 1024 / 1024:.1f} MB  |  Dauer: {dauer}s")
            if input("  Ordner oeffnen? (j/n) > ").strip().lower() == "j":
                os.startfile(str(Path(exe).parent))
        else:
            print(col((248, 113, 113), "  Build wurde nicht abgeschlossen (siehe Meldung oben)."))
        if input("  Nochmal bauen? (j/n) > ").strip().lower() != "j":
            print("  Bis zum naechsten Build!")
            return
        print()

if __name__ == "__main__":
    main()

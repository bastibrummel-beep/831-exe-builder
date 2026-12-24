# 831 EXE BUILDER

Cleane Console-UI zum Bauen von EXE-Dateien aus einem Projektordner.

Fuer mehr Tools gehe auf unseren Discord: https://discord.gg/CDcxQ3zhC

## So geht's

1. `831-Exe-Builder.exe` herunterladen und starten
   (beim Oeffnen oeffnet sich auch der Discord-Link)
2. Ordner waehlen: Enter druecken (Ordner-Dialog) oder Pfad einfuegen
3. Die Sprache wird automatisch erkannt und die EXE gebaut
4. Am Ende steht der Pfad zur fertigen EXE in der Konsole

## Unterstuetzte Sprachen

Automatisch erkannt werden:

- Python (PyInstaller, wird bei Bedarf per pip installiert)
- Go
- Rust (Cargo)
- C# / .NET (dotnet publish, Single File)
- C++ direkt (g++/clang++) und mit CMake
- Node.js / Electron (electron-builder oder npm build-Script)
- Java / Kotlin (Maven oder Gradle, EXE via jpackage)
- Flutter / Dart (Windows-Build)
- Zig
- Pascal (FreePascal)
- Nim

Bei anderen Sprachen fragt der Builder den eigenen Build-Befehl ab
(z. B. `pyinstaller --onefile main.py`) und fuehrt ihn im Projektordner aus.

## Aus dem Source Code bauen

Voraussetzung: Python 3.10+ und PyInstaller

```powershell
pip install pyinstaller
pyinstaller --noconfirm --clean --onefile --name 831-Exe-Builder main.py
```

Die fertige `831-Exe-Builder.exe` liegt danach in `dist\`.

## Direkt ausfuehren (ohne EXE)

```powershell
python main.py
```

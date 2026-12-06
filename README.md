# Crossroads

Android game prototype written in **Python + Kivy**.

Current state: animated title screen.
A detective stands on a road that splits into three paths; the middle path leads to the START sign.
The other two paths are locked ("SOON") for future chapters.

## Run on a computer
    pip install kivy
    python main.py

## Build the Android APK
Every push to `main` runs the GitHub Action in `.github/workflows/build.yml`.
When it finishes, open **Actions → latest run → Artifacts → crossroads-apk** and download the APK.

## Roadmap
- Chapter 1 gameplay
- Characters, items and dialogue
- Save system, sound and music

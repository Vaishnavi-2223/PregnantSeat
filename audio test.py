import subprocess

subprocess.call([
    'PowerShell', '-Command',
    'Add-Type -AssemblyName System.Speech; '
    '$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; '
    '$s.Speak("Hello, this is a test")'
])
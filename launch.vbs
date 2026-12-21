Set objShell = CreateObject("WScript.Shell")

objShell.CurrentDirectory = "C:\Users\bvysh\OneDrive\Desktop\multi-agent-ai-automation"

objShell.Run "cmd /c python -m streamlit run app.py", 0, False

WScript.Sleep 4000

objShell.Run "http://localhost:8502"
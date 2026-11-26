Set shell = CreateObject("WScript.Shell")
shell.CurrentDirectory = "d:\widget"
shell.Run "pythonw.exe d:\widget\go.py", 0, False
shell.Run "pythonw.exe d:\widget\games_box.py", 0, False
shell.Run "pythonw.exe d:\widget\code_box.py", 0, False

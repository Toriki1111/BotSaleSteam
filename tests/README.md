# Offline tests

Install the project requirements first. Run from the repository root.
The tests mock both CheapShark and Discord. No webhook is needed.

PowerShell

```powershell
$env:PYTHONPATH = "src"
python -X utf8 -m unittest discover -s tests -v
```

Linux and macOS

```sh
PYTHONPATH=src python -m unittest discover -s tests -v
```

"""Local AI helper (python -m pssd.assist): runs on your own computer, not in the weekly job.

Detects the hardware, recommends a local model from a refreshable list, starts
Ollama or LM Studio with it, asks it to review the weekly report, and prints a
ready-to-paste prompt for Claude. Standard library only. See LOCAL_AI.md.
"""

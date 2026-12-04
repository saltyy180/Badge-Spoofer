# Discord Badge Spoofer

hey, this is a clean utility I put together to automate game playtime, game variety metrics, and streaming hours for Discord profiles (great for picking up those badge milestones). 

no bloat, no webhooks stealing your tokens, just local execution using Discord's actual telemetry/science API endpoints.

---

### features
- **Game Time Injection PATCHED:** simulate playtime across thousands of detectable games simultaneously.
- **Game Variety Farming:** rotate distinct titles efficiently to log hours across a wide game catalog.
- **Automated Streaming :** gateway live-streaming hours counter to push through streamer tiers.
- **Executable Fingerprinting:** binds your telemetry headers via PowerShell PE file analysis so your stats blend in natively.
- **Sleek Custom UI:** custom-built terminal interface with arrow key navigation and clean color styling.

---

### getting started

1. **prerequisites:**
   - make sure you have **Python 3.8+** installed and added to your system PATH.
   - for streaming features, you'll also need **Node.js** installed.

2. **installation:**
   clone or download the files into a local folder, making sure the file structure stays intact (`lib/`, `Streamer/`, `Watcher/`, etc.).

3. **running the utility:**
   just double-click the `start.bat` file, or run it manually via terminal:
   ```bash
   python spoofer.py
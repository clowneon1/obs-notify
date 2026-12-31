# OBS Recording Notification

A modern, Shadowplay-style notification for OBS Studio that shows when recording starts and stops, and when replays and clips are saved.

<img src="Instructions/recpopup.png" width="128" height="128" alt="Notification Preview">

## One-click install (Windows)

1. Close OBS Studio completely (check the system tray).
2. Download this repo (**Code > Download ZIP**) and extract it, or clone it.
3. Double-click **`install.bat`**.
4. Start OBS. The script is already loaded. Check **Tools > Scripts**.

The installer:

- asks where to install. Press Enter for the default `%APPDATA%\obs-recording-notification`, or type a custom folder
- copies the script and the bundled embedded Python 3.6.8 into that folder
- points OBS at that Python (`Path64bit` in `%APPDATA%\obs-studio\user.ini`)
- adds the script to your active scene collection
- makes a `.pre-install-<time>.bak` backup of every file it edits

To remove it: delete the script entry in **Tools > Scripts**, and delete the install folder (default `%APPDATA%\obs-recording-notification`, or the custom folder you chose). Restore the `.pre-install` backups if you want the original OBS files back.

If the installer cannot find your scene collection, it still installs the files. Then add the script once by hand: **Tools > Scripts > +** and select `%APPDATA%\obs-recording-notification\obs_recording_notification.py`.

## Features

- **Modern design**
  - Dark theme with subtle borders
  - Color-coded indicators: red for recording started, green checkmark for saved/stopped, blue for replay saved
- **Smooth animations**
  - Fade in/out, 3 second display by default (configurable 1-10 seconds)
- **Reliable operation and plugin support**
  - Standard OBS recording start/stop and Replay Buffer saves
  - Aitum Vertical / Canvas support: vertical recording, vertical backtrack (clip) saved, vertical streaming
  - Script settings: toggle vertical notifications, "Vertical" prefix, custom output names, display duration
  - Always on top, borderless, top-right corner

## Preview

![Recording Started](Instructions/recording.png)
![Recording Saved](Instructions/recording_saved.png)
![Replay Saved](Instructions/replay_saved.png)

## Manual install (if you do not want the installer)

1. Open OBS and go to **Tools > Scripts**.
2. In the **Python Settings** tab, select the `python-3.6.8-embed-amd64` folder from this repo.
3. In the **Scripts** tab, click **+** and add `obs_recording_notification.py`.
4. Restart OBS Studio.

![Python Setup](Instructions/python%20select.PNG)

## Requirements

- Windows 10 or 11 (64-bit)
- OBS Studio 28.0 or newer
- Python 3.6.8 with Tkinter (included here as `python-3.6.8-embed-amd64`)

## Troubleshooting

- Restart OBS and check the script console (**Tools > Scripts**, select the script, then **Script Log**).
- The notification is shown in the top-right corner.
- If the installer says OBS is running, close OBS fully and run it again.

## Credits

Original script by **ShadowXDGamer**. If you like it, you can [buy them a coffee](https://www.buymeacoffee.com/shadowxdgamer).

This repo adds the one-click installer and bundles the Python runtime. The original author's license terms were not included with the script. Check with the author before reusing it outside your own setup.

# Overdrive desktop artwork

Run `python3 overdrive/style/preview.py` from the project root while kx-preview-94 is running. Close the Start menu and Control Center first. The script copies the selected artwork and app files into the preview home, preserves the original app files under build/kxlab/before-style and stores XFCE settings in the user's style/prior.json. Reopen applications to pick up new icons and pointers. A noVNC client may render its own pointer.

Use `--test` to send another test notification or `--undo` to restore the saved preferences and app files. Theme assets stay available after undo. A minimal Docker preview without notify-send uses a five-second GTK sample. The ISO includes xfce4-notifyd and libnotify and applies the theme on first login. The critical notification border depends on the daemon supplying the critical CSS class.

The ISO sources are under overdrive/home/.icons/KinetiX and overdrive/home/.themes/KinetiX. SVG copies implement icon aliases without symlinks. The binary Xcursor files have sizes 24, 32 and 48. Source vectors and hotspots are under pointers. The Start button continues to use the original x.png.

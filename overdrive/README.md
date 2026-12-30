# KinetiX Overdrive · Fedora 45

The build reads the repository directly. Everything under `overdrive/home/` is installed in the live gamer account. Keep that tree free of keys, logs, browser profiles and private data. The preview home under build/ is separate.

## Edit the desktop

| Feature | Source under overdrive/home |
|---|---|
| Startup and wallpaper | .config/overdrive.sh and .config/overdrive.png |
| Window frames and GTK | .themes/KinetiX-Overdrive and .config/gtk-3.0 |
| XFCE configuration | .config/xfce4/xfconf/xfce-perchannel-xml |
| Floating panel | .local/share/kinetix/dock/repair.py and layout.xml |
| Start menu | .local/share/kinetix/float |
| Control Center and Game Mode | .local/share/kinetix/control |
| Shell and Caps Lock | .kinetix.bash |
| Application shortcuts | .local/share/applications |

The desktop applies the panel at sign-in. Open Game Mode from Start or use kx-game. The kx-play wrapper applies saved settings to a launched program. External tools and GPU options require compatible hardware and drivers.

## Build and verify

Run `python3 overdrive/build.py --prepare` at the repository root for a local source and shell syntax check. This generates a Kickstart under build/ and creates an empty ISO output directory. It does not run Docker. Keep the working Fedora Dockerfiles, Kickstart, scripts/build-iso.sh and scripts/kinetix-live.py in Git.

Push relevant changes to main or run **Actions → KinetiX Overdrive ISO → Run workflow**. The workflow uses an ephemeral Linux runner and the repository Docker build chain. It needs loop devices, sufficient disk space and privileged Docker support for livecd-creator. Only run trusted changes. Review the original Kickstart for passwords, sudo and autologin settings before distributing images.

Download the artifact within three days. Extract it and run `sha256sum -c KinetiX.iso.sha256`. A checksum detects corruption. Boot entries and headless checks do not verify a graphical boot. Test in a VM before release.

Edit packages.txt for required desktop tools and exclude.txt for optional app exclusions. The builder checks the installed RPM names and writes the list to /etc/kinetix/packages.txt in the live system. Review dependencies when adding exclusions. A conflict can fail a build. The manifest includes drivers and system libraries even when their graphical applications are excluded.

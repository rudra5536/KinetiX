"""Prepare or build the KinetiX XFCE live image from repository sources."""
import base64,fnmatch,hashlib,io,os,re,shutil,subprocess,sys,tarfile
from pathlib import Path
from xml.etree import ElementTree as ET
root=Path.cwd()
src='fedora/kickstarts/kinetix-live.ks'
base=root/'overdrive'
def lines(name):
    values=[v.split('#')[0].strip() for v in (base/name).read_text().splitlines()]
    return [v for v in values if v]
packages=lines('packages.txt')
remove=lines('exclude.txt')
if not remove or not all(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9+._-]*[*]?',p) for p in packages+remove):
    sys.exit('Review package lists. Only RPM names and terminal wildcards are allowed.')
def check(cond,msg):
    if not cond:raise SystemExit(msg)
def access_files():
    folder=base/'access'
    buf=io.BytesIO()
    subprocess.run(['bash','-n',folder/'install.sh'],check=True)
    with tarfile.open(mode='w:gz',fileobj=buf) as tar:
        for name in ('Main.qml','Lock.qml','metadata.desktop','backdrop.jpg','screen.py'):
            path=folder/name
            check(path.is_file() and not path.is_symlink(),'Missing screen source '+name)
            if name.endswith('.py'):compile(path.read_bytes(),name,'exec')
            tar.add(path,arcname=name,recursive=False)
    return base64.encodebytes(buf.getvalue()).decode()

def payload():
    buf=io.BytesIO()
    tree=base/'home'
    for name in ['.config/overdrive.png','.config/autostart/overdrive.desktop','.config/overdrive.sh',
                 '.local/share/applications/kinetix-game.desktop','.local/share/applications/kinetix-control.desktop',
                 *['.local/share/kinetix/'+x for x in ['dock/layout.xml','dock/repair.py','float/launcher.py',
                     'float/Menu.qml','float/x.png','control/control.py','control/engine.py','control/Control.qml']]]:
        check((tree/name).is_file(),'Missing desktop source '+name)
    with tarfile.open(mode='w:gz',fileobj=buf) as tar:
        for path in sorted(tree.rglob('*')):
            check(not path.is_symlink(),'Symlink in desktop sources: '+str(path))
            if not path.is_file() or '__pycache__' in path.parts:continue
            name=path.relative_to(tree).as_posix()
            data=path.read_bytes()
            if path.suffix=='.py':compile(data,name,'exec')
            if path.suffix in ('.menu','.xml'):ET.fromstring(data)
            if path.suffix in ('.sh','.bash'):subprocess.run(['bash','-n',path],check=True)
            t=tarfile.TarInfo(name);t.size=len(data);t.mode=0o644
            tar.addfile(t,io.BytesIO(data))
    return base64.encodebytes(buf.getvalue()).decode()
def boot_files():
    tree=base/'boot'
    subprocess.run(['bash','-n',tree/'install.sh'],check=True)
    compile((tree/'stage.py').read_text(),'stage.py','exec')
    buf=io.BytesIO()
    with tarfile.open(mode='w:gz',fileobj=buf) as tar:
        for sub in ('menu','kinetix'):
            for f in sorted((tree/sub).iterdir()):
                check(f.is_file() and not f.is_symlink(),'Unexpected boot file')
                tar.add(f,arcname=sub+'/'+f.name,recursive=False)
    return base64.encodebytes(buf.getvalue()).decode()

def make(ks,sh,build,out,optional):
    sh=sh.replace("/workspaces/KinetiX",str(root))
    check(ks.count('%packages')==1 and '%post --erroronfail' in ks,'Expected original live Kickstart with %post --erroronfail.')
    a=ks.index('\n',ks.index('%packages'));b=ks.index('%end',a)
    pk=ks[a:b].splitlines()
    check(any(line.strip() in ('@^lxqt-desktop-environment','@^xfce-desktop-environment') for line in pk),'Unknown desktop environment in Kickstart.')
    keep=[]
    for line in pk:
        n=line.strip()
        if n in ['gnome-themes-extra','@^lxqt-desktop-environment','@^xfce-desktop-environment','openbox'] or n.lower().startswith('lxqt') or any(fnmatch.fnmatch(n,p) for p in remove):continue
        keep.append(line)
    for n in ['@^xfce-desktop-environment']+packages+optional+['-'+p for p in remove]:
        if n not in keep:keep.append(n)
    ks=ks[:a]+'\n'+'\n'.join(keep)+'\n'+ks[b:]
    ks=ks.replace('Session=lxqt.desktop','Session=xfce.desktop').replace('0.1.0-alpha','0.2.0-alpha').replace('Velocity','Overdrive')
    check('gamer' in ks and 'Session=xfce.desktop' in ks,'Expected the gamer live account and SDDM session settings.')
    i=ks.index('%end',ks.index('%post --erroronfail'))
    post="""
set -e
id gamer
test -f /usr/share/xsessions/xfce.desktop
test -f /etc/xdg/menus/xfce-applications.menu
mkdir -p /etc/kinetix /home/gamer/Games /home/gamer/Downloads
echo 0.2.0-alpha > /etc/kinetix/version
echo Overdrive > /etc/kinetix/codename
base64 -d > /tmp/kx-live.tgz <<'KX_ASSETS'
"""+payload()+"""KX_ASSETS
tar --no-same-owner -xzf /tmp/kx-live.tgz -C /home/gamer
rm -f /tmp/kx-live.tgz
echo >> /home/gamer/.bashrc
echo '. "$HOME/.kinetix.bash"' >> /home/gamer/.bashrc
base64 -d >/tmp/kinetix-access.tgz <<'KX_SCREENS'
"""+access_files()+"""KX_SCREENS
"""+(base/'access/install.sh').read_text()+"""
mkdir -p /etc/sddm.conf.d
printf '[Autologin]\\nUser=gamer\\nSession=xfce.desktop\\n' > /etc/sddm.conf.d/99-kinetix.conf
systemctl enable --force sddm.service
systemctl set-default graphical.target
rpm -qa --queryformat '%{NAME}\\n' > /etc/kinetix/packages.txt
sort -u -o /etc/kinetix/packages.txt /etc/kinetix/packages.txt
if grep -Ex '"""+'|'.join(re.escape(n).replace(r'\*','.*') for n in remove)+"""' /etc/kinetix/packages.txt; then
 echo 'Unexpected excluded packages in image'; exit 1
fi
for x in thunar xfce4-panel xfce4-terminal xfconf-query gamemoderun mangohud taskset; do command -v "$x"; done
(
 export HOME=/home/gamer QT_QPA_PLATFORM=offscreen XDG_CURRENT_DESKTOP=XFCE PYTHONDONTWRITEBYTECODE=1
 cd "$HOME/.local/share/kinetix"
 /usr/bin/python3 control/control.py --check
 /usr/bin/python3 control/control.py --game --check
 /usr/bin/python3 float/launcher.py --check
 rm -rf float/icons
)
chown -R gamer:$(id -gn gamer) /home/gamer
echo KX_DESKTOP_CHECK_PASSED
"""
    post+="mkdir -p /tmp/kx-boot\nbase64 -d <<'KX_BOOT' | tar -xz -C /tmp/kx-boot\n"
    post+=boot_files()+"KX_BOOT\n"+(base/'boot/install.sh').read_text()+"\n"
    ks=ks[:i]+post+ks[i:]
    ks+="\n%post --nochroot --erroronfail\nset -e\n/usr/bin/python3 - <<'KX_STAGE'\n"
    ks+=(base/'boot/stage.py').read_text()+"\nKX_STAGE\n%end\n"
    check(src in sh and '$PWD/iso:/output' in sh and re.search(r'(?m)^\s*cd iso\s*$',sh),'Unrecognized build script. Original files unchanged.')
    sh=sh.replace(src,build+'/live.ks').replace('$PWD/iso:/output','$PWD/'+out+':/output').replace('build/iso-build.log',build+'/iso-build.log').replace('Velocity 0.1','Overdrive 0.2')
    sh=re.sub(r'(?m)^(\s*)cd iso[ \t]*$',r'\g<1>cd '+out,sh)
    sh=re.sub(r'(?m)^(\s*mkdir -p [^\n]*?)\biso/(?=\s|$)',r'\g<1>'+out+'/',sh)
    check(not re.search(r'(?<![\w-])iso/(?!xfce[0-9]*\b)',sh),'Additional ISO output paths detected. Original files unchanged.')
    return ks,sh
def main():
    check((root/src).is_file() and (root/'scripts/build-iso.sh').is_file(),'Run from /workspaces/KinetiX.')
    stamp='xfce'
    idx=1
    while (root/'build'/stamp).exists() or (root/'iso'/stamp).exists() or (root/'build'/(stamp+'.sh')).exists():
        idx+=1;stamp='xfce'+str(idx)
    build='build/'+stamp;out='iso/'+stamp
    optional=[]
    if '--prepare' not in sys.argv:
        print('Checking local builder and optional theme packages...',flush=True)
        subprocess.run(['docker','image','inspect','kinetix-iso:45'],stdout=subprocess.DEVNULL,check=True)
        try:
            r=subprocess.run(['docker','run','--rm','--pull=never','kinetix-iso:45','dnf5','-q','repoquery','--queryformat','%{name}\n','papirus-icon-theme','arc-theme','rsms-inter-fonts','jetbrains-mono-fonts'],capture_output=True,text=True,timeout=100)
            optional=sorted(set(r.stdout.split()) & set('papirus-icon-theme arc-theme rsms-inter-fonts jetbrains-mono-fonts'.split()))
        except subprocess.TimeoutExpired:pass
    ks,sh=make((root/src).read_text(),(root/'scripts/build-iso.sh').read_text(),build,out,optional)
    (root/build).mkdir(parents=True)
    (root/out).mkdir(parents=True)
    (root/build/'live.ks').write_text(ks)
    script=root/(build+'.sh');script.write_text(sh)
    subprocess.run(['bash','-n',script],check=True)
    print('Prepared',build+'/live.ks','and',build+'.sh','\nOutput:',out,'\nOptional theme packages:',optional,flush=True)
    if '--prepare' in sys.argv:return
    print('Free workspace space: %.1f GiB'%(shutil.disk_usage(root).free/2**30),flush=True)
    subprocess.run(['docker','run','--rm','--pull=never','-v',str(root/build/'live.ks')+':/live.ks:ro','kinetix-iso:45','ksvalidator','/live.ks'],check=True)
    subprocess.run(['bash','-eo','pipefail',script],check=True)
    images=list((root/out).glob('*.iso'))
    check(len(images)==1 and images[0].stat().st_size>100000000,'Expected a single new live ISO. Check the build log.')
    iso=images[0]
    result=subprocess.run(['docker','run','--rm','--pull=never','-v',str(iso)+':/new.iso:ro','kinetix-iso:45','xorriso','-indev','/new.iso','-report_el_torito','plain','-ls','/LiveOS','-ls','/isolinux/kx'],check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    print(result.stdout)
    check(all(x in result.stdout for x in ('BIOS','UEFI','squashfs.img','theme.txt','velocity.png')),'ISO missing expected boot entries or filesystem')
    with iso.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    (iso.parent/(iso.name+'.sha256')).write_text(digest+'  '+iso.name+'\n')
    (root/'build/xfce-last.txt').write_text(str(iso.relative_to(root)))
    print('KinetiX XFCE image:',iso,'\nSHA256',digest)
if __name__=='__main__':
    try:main()
    except KeyboardInterrupt:sys.exit('Stopped.')
    except FileNotFoundError as e:sys.exit('Missing file or program: '+str(e.filename))
    except subprocess.CalledProcessError as e:sys.exit('Build stopped at '+str(e.cmd[:5])+'. Check the preceding errors.')

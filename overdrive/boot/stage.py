"""Run during livecd-creator's non-chroot post script before ISO mastering."""
import os
import re
import shutil
import subprocess as sp
import tempfile
from pathlib import Path

GFX = """
# KinetiX Overdrive
set timeout_style=menu
set timeout=7
set menu_color_normal=light-gray/black
set menu_color_highlight=black/light-green
search --no-floppy --file --set=kxdev /isolinux/kx/theme.txt
if [ -n "$kxdev" ]; then
    insmod all_video
    insmod gfxterm
    insmod gfxmenu
    insmod png
    set gfxmode=1600x900,1280x720,1024x768,auto
    if loadfont ($kxdev)/isolinux/kx/unicode.pf2 || loadfont unicode; then
        if terminal_output gfxterm; then
            set theme="($kxdev)/isolinux/kx/theme.txt"
            export theme
        fi
    fi
fi
"""
BIOS = """
timeout 70
menu background kx.png
menu title KinetiX Overdrive
menu rows 8
menu margin 5
menu vshift 8
menu color title 1;37;40 #ffc7ff00 #00000000 none
menu color border 30;40 #00000000 #00000000 none
menu color unsel 37;40 #fff1f5fa #c0090b0e none
menu color sel 30;42 #ff090b0e #ffc7ff00 none
menu color timeout 37;40 #ffc7ff00 #00000000 none
"""
def args(s):
    if re.search(r'\b(?:nomodeset|rd.plymouth=0|plymouth.enable=0|single|rescue)\b',s):
        return s
    if not re.search(r'\b(?:root=live:|rd.live.image|liveimg)',s):
        return s
    return s.rstrip()+''.join(' '+v for v in ['quiet','rhgb','splash'] if v not in s.split())

def style(text,uefi):
    marker=r'(?im)^\s*(?:menuentry|submenu)\s+' if uefi else r'(?im)^[ \t]*label\s+'
    if not re.search(marker,text):return text
    changed=[]
    for line in text.splitlines():
        if re.match(r'^\s*(?:linux(?:efi|16)?|append)\s+',line,re.I):
            line=args(line)
        if re.match(r'^\s*(?:menuentry|menu label)\s+',line,re.I):
            line=re.sub(r'KinetiX(?: OS)?(?! Overdrive)', 'KinetiX Overdrive',line)
        if not uefi and re.match(r'^\s*(?:timeout\s|menu\s+(?:background|title|rows|margin|vshift)\s)',line,re.I):
            continue
        changed.append(line)
    text='\n'.join(changed)+'\n'
    return re.sub(marker,lambda m:(GFX if uefi else BIOS)+m[0],text,count=1)

def stage(root,inst):
    if root==Path('/') or inst==Path('/'):raise ValueError('Unexpected staging path')
    bios=root/'isolinux'
    src=inst/'tmp/kx-boot'
    init=src/'live.img'
    targets=[p for p in bios.glob('initrd*.img') if p.is_file()]
    if len(targets)!=1:raise RuntimeError(f'Expected one live initrd, got {targets}')
    # Replace only the staged initrd, not a hard-linked kernel package file.
    tmp=bios/'kx-initrd.new'
    shutil.copyfile(init,tmp)
    tmp.replace(targets[0])
    shutil.copytree(src/'menu',bios/'kx',dirs_exist_ok=True)
    for folder in (inst/'usr/share/grub',inst/'usr/share/grub2',inst/'boot/grub2/fonts',Path('/usr/share/grub'),Path('/usr/share/grub2')):
        font=folder/'unicode.pf2'
        if font.is_file():
            shutil.copyfile(font,bios/'kx/unicode.pf2')
            break
    shutil.copyfile(src/'menu/kx.png',bios/'kx.png')
    cfg=bios/'isolinux.cfg'
    old=cfg.read_text()
    new=style(old,False)
    if 'menu background kx.png' not in new or 'rhgb' not in new:raise ValueError('Unknown BIOS menu format')
    cfg.write_text(new)
    count=0
    for p in root.rglob('*'):
        if p.name.lower() not in ('grub.cfg','bootx64.conf') or not p.is_file():continue
        text=p.read_text()
        themed=style(text,True)
        if themed!=text:
            p.write_text(themed)
            print('Styled',p)
            count+=1
    # Some versions carry a second configuration inside the FAT boot image.
    image=bios/'efiboot.img'
    if image.is_file() and shutil.which('mcopy'):
        with tempfile.TemporaryDirectory() as d:
            for name in ['grub.cfg','BOOTX64.conf']:
                dest=Path(d)/name
                copy=['mcopy','-o','-i',str(image)]
                target='::/EFI/BOOT/'+name
                if sp.run(copy+[target,str(dest)],stderr=sp.DEVNULL).returncode:continue
                text=dest.read_text()
                themed=style(text,True)
                if themed!=text:
                    dest.write_text(themed)
                    sp.run(copy+[str(dest),target],check=True)
                    count+=1
    if not count:raise RuntimeError('No EFI GRUB menu found under '+str(root))
    shutil.rmtree(src)
    print('KX_BOOT_STAGE_OK',count,'GRUB configurations, BIOS menu and',targets[0])

if __name__=='__main__':
    stage(Path(os.environ['LIVE_ROOT']).resolve(),Path(os.environ['INSTALL_ROOT']).resolve())

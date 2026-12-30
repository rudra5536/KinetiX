import QtQuick 2.15
Rectangle {
 id:root;width:970;height:612;color:"#0e1115"
 property int page:gameApp ? 4 : (profilePage ? 1 : 0)
 property var tuning:dataNow.tune||({})
 property var dataNow:core ? core.stats() : ({})
 property var history:[]
 property string feedback:""
 property string lime:"#c6ff00"
 property string muted:"#9ba9b9"
 property real body:width-246
 function go(key) {feedback=core.action(key);dataNow=core.stats();clearTimer.restart()}
 Timer {id:clearTimer;interval:8500;onTriggered:root.feedback=""}
 Timer {interval:1500;running:true;repeat:true;onTriggered:{root.dataNow=core.stats();root.history=root.history.concat([root.dataNow.cpu]).slice(-40);plot.requestPaint()}}
 component T: Text {color:"#f2f5fa";font.family:"Inter";font.pixelSize:14;renderType:Text.NativeRendering}
 component Tag: T {color:root.muted;font.pixelSize:11;font.letterSpacing:1.25;font.bold:true}
 component Card: Rectangle {radius:13;color:"#181d24";border.color:"#2b323c"}
 component Btn: Rectangle {
    id:btn;property string label:"";property bool primary:false;signal pressed()
    height:39;width:145;radius:8;color:primary?(hover.containsMouse?"#dbff5b":root.lime):(hover.containsMouse?"#333f49":"#242d37")
    T {anchors.centerIn:parent;text:btn.label;font.pixelSize:13;font.bold:true;color:btn.primary?"#0d1307":"#eef2f8"}
    MouseArea{id:hover;anchors.fill:parent;cursorShape:Qt.PointingHandCursor;hoverEnabled:true;onClicked:btn.pressed()}
 }
 Rectangle{width:190;height:parent.height;color:"#14181e"
   Image{x:24;y:23;width:34;height:34;source:"x.png";fillMode:Image.PreserveAspectFit}
   T{x:68;y:22;text:"KinetiX";font.pixelSize:20;font.bold:true}
   Tag{x:69;y:48;text:"OVERDRIVE";font.pixelSize:9;color:root.lime}
   Column{x:12;y:101;spacing:7
     Repeater{model:["Overview","Profiles","Controls","CPU + GPU","Game Mode","Cleanup"]
       Rectangle{width:166;height:45;radius:9;color:index===root.page?"#2b361a":nav.containsMouse?"#212933":"transparent"
         T{x:14;anchors.verticalCenter:parent.verticalCenter;text:"0"+(index+1);color:index===root.page?root.lime:root.muted;font.pixelSize:11;font.bold:true}
         T{x:46;anchors.verticalCenter:parent.verticalCenter;text:modelData;color:index===root.page?root.lime:"#d0d9e2";font.bold:true}
         MouseArea{id:nav;anchors.fill:parent;hoverEnabled:true;cursorShape:Qt.PointingHandCursor;onClicked:{root.page=index;root.feedback=""}}
       }
     }
   }
   Rectangle{x:22;y:parent.height-88;width:144;height:1;color:"#303742"}
   Tag{x:22;y:parent.height-65;text:"ENVIRONMENT";font.pixelSize:10}
   T{x:22;y:parent.height-43;text:"Fedora 45   /   XFCE";font.pixelSize:12}
 }
 Item{x:218;y:26;width:root.body;height:root.height-52
    Tag{y:1;text:"CONTROL CENTER";color:root.lime}
    T{y:23;text:["System overview","Performance profiles","Quick controls","CPU + GPU tuning","Game Mode","Cleanup"][root.page];font.bold:true;font.pixelSize:28}
    Btn{anchors.right:parent.right;y:8;label:root.tuning.enabled?"Game Mode on":root.dataNow.profile+"  ·  Profile";onPressed:root.page=root.tuning.enabled?4:1}
    Item{anchors.fill:parent;visible:root.page===0
      Row{y:85;spacing:12
        Repeater {model:["CPU","Memory","Home"]
          Card{width:(root.body-24)/3;height:142
            property int v:[root.dataNow.cpu,root.dataNow.ram,root.dataNow.storage][index]
            property string tint:[root.lime,"#73ddff","#bba6ff"][index]
            T{x:17;y:15;text:modelData;color:root.muted;font.bold:true;font.pixelSize:13}
            T{x:16;y:37;text:parent.v+"%";font.bold:true;font.pixelSize:30}
            Rectangle{x:17;y:87;width:parent.width-34;height:5;radius:3;color:"#323b46"
               Rectangle{width:parent.width*parent.parent.v/100;height:5;radius:3;color:parent.parent.tint}
            }
            T{x:17;y:106;font.pixelSize:12;color:root.muted;text:[root.dataNow.threads+" logical CPUs",root.dataNow.mem,root.dataNow.free][index]}
          }
        }
      }
      Card{y:243;width:parent.width;height:176+(root.height-612)
        T{x:18;y:17;text:"CPU activity";font.bold:true}
        T{anchors.right:parent.right;anchors.rightMargin:18;y:17;text:"Last 60 seconds";color:root.muted;font.pixelSize:12}
        Canvas{id:plot;x:18;y:51;width:parent.width-36;height:parent.height-67
          onPaint:{
           var ctx=getContext("2d");ctx.clearRect(0,0,width,height)
           ctx.strokeStyle="#303842";ctx.lineWidth=1
           for(var n=0;n<5;n++){var yy=n*(height-2)/4+1;ctx.beginPath();ctx.moveTo(0,yy);ctx.lineTo(width,yy);ctx.stroke()}
           var h=root.history;if(!h.length)return
           ctx.fillStyle="#c6ff00"
           for(var i=0;i<h.length;i++){var v=Math.max(2,h[i]*(height-3)/100);ctx.fillRect((40-h.length+i)*width/40,height-v,width/40-3,v)}
          }
        }
        T{anchors.centerIn:parent;text:"Collecting the first sample…";visible:root.history.length===0;color:root.muted}
      }
      Row{y:root.height-171;spacing:9
        Repeater{model:["Terminal","Files","Task Manager","XFCE Settings"]
          Btn{label:modelData;width:(root.body-27)/4;onPressed:root.go(modelData)}
        }
      }
      T{y:root.height-119;text:"Live session metrics. Home shows disk space used.";font.pixelSize:12;color:root.muted}
    }
    Item{anchors.fill:parent;visible:root.page===1
      property var hw: root.dataNow.hardware || ({})
      id:performance
      Card{y:80;width:parent.width;height:162
        Tag{x:19;y:15;text:"HARDWARE";color:root.lime}
        T{x:19;y:38;text:performance.hw.model||"";width:parent.width-175;elide:Text.ElideRight;font.bold:true;textFormat:Text.PlainText}
        T{x:19;y:62;text:performance.hw.gpu||"";width:parent.width-175;elide:Text.ElideRight;font.pixelSize:13;color:root.muted;textFormat:Text.PlainText}
        Btn{anchors.right:parent.right;anchors.rightMargin:15;y:21;width:116;label:"Rescan";onPressed:root.go("scan")}
        Rectangle{x:19;y:92;height:1;width:parent.width-38;color:"#313b45"}
        T{x:19;y:104;text:performance.hw.memory+"   /   "+performance.hw.capacity+"   /   Recommended: "+performance.hw.recommended;font.bold:true;color:root.lime}
        T{x:19;y:130;text:performance.hw.reason||"";color:root.muted;font.pixelSize:12}
        Btn{anchors.right:parent.right;anchors.rightMargin:15;y:105;width:116;label:performance.hw.auto?"Auto on":"Enable auto";primary:performance.hw.auto||false;onPressed:root.go("Auto")}
      }
      Grid{y:255;columns:2;spacing:10
        Repeater{model:["Lite","Standard","Ultra","Extreme"]
          Card{width:(root.body-10)/2;height:86;border.color:root.dataNow.profile===modelData?root.lime:"#2b323c"
            T{x:15;y:13;text:modelData;font.bold:true;font.pixelSize:18}
            T{x:15;y:52;font.pixelSize:12;color:root.muted;text:["Outline moves and resizes. No effects.","Live movement without compositing.","Compositing without window shadows.","Compositing with window shadows."][index]}
            Btn{anchors.right:parent.right;anchors.rightMargin:12;y:10;height:32;width:91;label:root.dataNow.profile===modelData?(performance.hw.auto?"Pin":"Active"):"Apply";onPressed:root.go(modelData)}
          }
        }
      }
      T{y:455;color:root.muted;font.pixelSize:12;text:"Apply or Pin switches to manual. Auto selects a profile at sign-in. Game Mode temporarily takes priority."}
      Btn{y:485;label:"Restore original";onPressed:root.go("Restore")}
      Btn{x:155;y:485;width:196;label:"Profile FPS cap: "+(root.tuning.cap==="Profile"?root.tuning.limit:"Off");enabled:root.tuning.hasHud||false;opacity:enabled?1:0.55;onPressed:root.go("profile-cap")}
      T{x:364;y:498;font.pixelSize:12;color:root.muted;text:root.tuning.hasHud?"Applies to new game launches.":"FPS caps need MangoHud."}
    }
    Item{anchors.fill:parent;visible:root.page===2
      Card{width:parent.width;y:87;height:176
        T{x:19;y:19;text:"Caps Lock   ·   "+root.dataNow.caps;font.bold:true;font.pixelSize:18}
        T{x:19;y:49;text:"Shared keyboard state on XFCE desktop";color:root.muted;font.pixelSize:13}
        Btn{anchors.right:parent.right;anchors.rightMargin:18;y:20;label:"Turn off";primary:root.dataNow.caps==="On";onPressed:root.go("clear")}
        Rectangle{x:17;width:parent.width-34;height:1;y:86;color:"#313a45"}
        T{x:19;y:103;text:"Start Bash with Caps Lock off";font.bold:true}
        T{x:19;y:130;text:"Applies to new interactive Bash shells on this desktop.";font.pixelSize:12;color:root.muted}
        Btn{anchors.right:parent.right;anchors.rightMargin:18;y:109;label:root.dataNow.auto?"Enabled":"Disabled";primary:root.dataNow.auto;onPressed:root.go("auto")}
      }
      Tag{x:1;y:294;text:"DESKTOP SETTINGS"}
      Grid{columns:2;y:322;spacing:12
        Repeater{model:["Appearance","Wallpaper","Display","Keyboard"]
          Btn{width:(root.body-12)/2;height:54;label:modelData;onPressed:root.go(modelData)}
        }
      }
    }
    Item{anchors.fill:parent;visible:root.page===3
       T{y:74;color:root.muted;text:"Click a setting to cycle options. Applies to games started with this launcher or kx-play.";font.pixelSize:13}
       Column{y:110;spacing:8
         Repeater{model:["CPU affinity","Mesa GPU","Shader cache","Frame limit","Performance overlay","Feral GameMode"]
           Card{height:61;width:root.body
             property bool avail:[root.tuning.cores>1,root.tuning.hasGpu,true,root.tuning.hasHud,root.tuning.hasHud,root.tuning.hasFeral][index]
             T{x:15;y:9;text:modelData;font.bold:true}
             T{x:15;y:33;color:root.muted;font.pixelSize:12;text:[root.tuning.cores+" logical CPUs available. Leave All for full access.","Select an accessible Intel or AMD Mesa render device.","Reuse Mesa shaders across runs when supported.","MangoHud cap for compatible games.","MangoHud FPS, frame time and load.","Request on-demand optimization via gamemoderun."][index]}
             Btn{anchors.right:parent.right;anchors.rightMargin:12;y:11;width:175;enabled:parent.avail;opacity:enabled?1:0.65
               label:enabled?[root.tuning.cpu,root.tuning.gpu,root.tuning.cache?"On":"Off",root.tuning.cap==="Off"?"Off":(root.tuning.cap==="Profile"?"Auto · "+root.tuning.limit:root.tuning.cap)+" FPS",root.tuning.overlay?"On":"Off",root.tuning.feral?"On":"Off"][index]:["All","No Mesa device","","Needs MangoHud","Needs MangoHud","Not installed"][index]
               onPressed:root.go(["cpu","gpu","cache","cap","overlay","feral"][index])
             }
           }
         }
       }
    }
    Item{anchors.fill:parent;visible:root.page===4
       Card{y:86;width:parent.width;height:157;border.color:root.tuning.enabled?root.lime:"#38434d"
          Tag{x:21;y:21;color:root.lime;text:"DESKTOP EFFECTS"}
          T{x:21;y:45;font.pixelSize:26;font.bold:true;text:root.tuning.enabled?"Game Mode active":"Game Mode off"}
          T{x:21;y:91;font.pixelSize:13;color:root.muted;text:"Turns off XFCE compositing and shadows until switched off."}
          T{x:21;y:114;font.pixelSize:13;color:root.muted;text:"Launch settings below work independently of this switch."}
          Btn{anchors.right:parent.right;anchors.rightMargin:20;y:39;label:root.tuning.enabled?"Turn off":"Turn on";primary:true;onPressed:root.go("boost")}
       }
       Card{y:258;width:parent.width;height:168
         Tag{x:20;y:18;text:"GAME LAUNCHER"}
         T{x:20;y:43;text:root.tuning.gameName;font.pixelSize:19;font.bold:true;width:parent.width-44;elide:Text.ElideMiddle}
         T{x:20;y:76;text:"CPU: "+root.tuning.cpu+"    /    GPU: "+root.tuning.gpu+"    /    FPS cap: "+root.tuning.limit;color:root.muted;font.pixelSize:13}
         Row{x:20;y:108;spacing:10
           Btn{label:"Choose game";onPressed:root.go("choose")}
           Btn{label:"Launch";primary:true;enabled:!!root.tuning.game;opacity:enabled?1:0.4;onPressed:root.go("run")}
           Btn{label:"Tune settings";onPressed:root.page=3}
         }
       }
       Btn{y:444;width:195;visible:!gameApp;label:"Open standalone app";onPressed:root.go("separate")}
       T{y:454;visible:gameApp;text:"Only launch trusted executables. Use kx-play for command-line arguments.";font.pixelSize:13;color:root.muted}
    }
    Item{anchors.fill:parent;visible:root.page===5
       Card{y:88;width:parent.width;height:173
         T{x:19;y:18;text:"Simplify the Start menu";font.bold:true;font.pixelSize:18}
         T{x:19;y:53;text:"Hide generic XFCE mail, browser shortcuts, About and MIME settings.";font.pixelSize:13;color:root.muted}
         T{x:19;y:78;text:"Installed applications stay available. Existing user overrides are preserved.";font.pixelSize:13;color:root.muted}
         Row{x:19;y:112;spacing:9
            Btn{label:"Hide shortcuts";primary:true;onPressed:root.go("hide")}
            Btn{label:"Restore shortcuts";onPressed:root.go("unhide")}
         }
       }
       Card{y:276;width:parent.width;height:195
         T{x:19;y:19;text:"Lean Fedora edition";font.bold:true;font.pixelSize:18}
         T{x:19;y:55;color:root.muted;font.pixelSize:13;text:"Build exclusions cover office, mail, chat, disc burning, scanning and casual game packages."}
         T{x:19;y:79;color:root.muted;font.pixelSize:13;text:"Keeps drivers, accessibility, updates, networking and gaming tools."}
         T{x:19;y:103;color:root.muted;font.pixelSize:13;text:"See the installed package list in /etc/kinetix/packages.txt."}
         Btn{x:19;y:136;label:"View package list";width:183;primary:true;onPressed:root.go("lean")}
       }
    }

    T{anchors.bottom:parent.bottom;anchors.bottomMargin:1;text:root.feedback||"KinetiX   /   Overdrive     •     Live XFCE";color:root.feedback?root.lime:root.muted;width:root.body;elide:Text.ElideRight;font.pixelSize:12}
 }
}

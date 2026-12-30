import QtQuick 2.15
Rectangle {
 id: root
 width: 1280; height: 720; color: "#090c10"
 property bool demo: typeof sddm === "undefined"
 property bool locked: false
 property bool busy: false
 property string statusText: ""
 property string power: ""
 property color lime: "#c6ff00"
 property color muted: "#aab4c1"
 property real inset: width*0.086
 property date now: new Date()
 property int selected: demo ? 0 : Math.max(0,sessionModel.lastIndex)
 readonly property bool small: width<940 || height<615
 function submit() {
   if (demo || busy || !user.text.trim().length) return
   if (sessions.count===0) { statusText="No desktop session found";return }
   busy=true
   statusText="Signing in…"
   sddm.login(user.text.trim(),secret.text,selected)
   secret.clear()
 }
 function reset() {
   busy=false; statusText="Couldn’t sign in. Check your username and password."
   secret.clear();secret.forceActiveFocus()
 }
 Connections {
   target: root.demo ? null : sddm
   function onLoginFailed() { root.reset() }
 }
 Timer {running: !root.locked;interval:1000;repeat:true;onTriggered:root.now=new Date()}
 Timer {id:cancelPower;interval:4000;onTriggered:root.power=""}
 component Label:Text {color:"#f3f6fa";font.family:"Inter";font.pixelSize:15;textFormat:Text.PlainText}
 component Meta:Label {font.bold:true;font.pixelSize:11;font.letterSpacing:2;color:root.muted}
 component Button:Rectangle {
    id:b;signal clicked()
    property string title:""
    property bool main:false
    width:115;height:42;radius:9;activeFocusOnTab:enabled
    color:main?(hover.containsMouse?"#d7ff51":root.lime):(hover.containsMouse?"#273039":"#eb151a21")
    border.color:activeFocus?"white":main?"transparent":"#38414b"
    Label{anchors.centerIn:parent;text:b.title;font.pixelSize:14;font.bold:true;color:b.main?"#101508":"#edf1f6"}
    MouseArea{id:hover;anchors.fill:parent;hoverEnabled:true;cursorShape:Qt.PointingHandCursor;onClicked:b.clicked()}
    Keys.onReturnPressed:clicked()
    Keys.onSpacePressed:clicked()
 }
 Image {anchors.fill:parent;source:"backdrop.jpg";fillMode:Image.Stretch;visible:root.width>=root.height*1.22}
 Rectangle{anchors.fill:parent;color:"#55090c10";visible:root.width<980}
 Row {x:root.inset;y:root.small?15:root.height*0.067;spacing:14
   Label{text:"KinetiX";font.bold:true;font.italic:true;font.letterSpacing:-1;font.pixelSize:26}
   Rectangle{width:1;height:17;y:8;color:"#59616b"}
   Meta{y:10;text:"OVERDRIVE";color:root.lime}
 }
 Label {anchors.right:parent.right;anchors.rightMargin:root.inset;y:root.small?20:root.height*0.067+5
   text:root.width>690?Qt.formatDateTime(root.now,"ddd, d MMM     HH:mm"):Qt.formatTime(root.now,"HH:mm")
   visible:!root.locked;font.pixelSize:16;font.bold:true
 }
 Item {
   visible:!root.locked
   x:root.inset;width:Math.min(398,root.width*(root.width<660?0.82:0.46))
   height:336;anchors.verticalCenter:parent.verticalCenter
   transformOrigin:Item.Left
   scale:Math.min(1,Math.max(0.65,(root.height-147)/height))
   Label{y:0;text:"Sign in";font.pixelSize:48;font.letterSpacing:-1.8;font.bold:true}
   Meta{y:81;text:"USERNAME"}
   Rectangle {y:102;width:parent.width;height:49;radius:9;color:"#e6151a21";border.color:user.activeFocus?root.lime:"#37404c"
     TextInput {id:user;x:16;width:parent.width-32;anchors.verticalCenter:parent.verticalCenter;clip:true;color:"white";font.pixelSize:17
       text:root.demo?"gamer":userModel.lastUser;readOnly:root.demo;enabled:!root.busy;activeFocusOnTab:true
       onAccepted:secret.forceActiveFocus()
       KeyNavigation.tab:secret
     }
   }
   Meta{y:174;text:"PASSWORD"}
   Rectangle {y:195;width:parent.width;height:49;radius:9;color:"#e6151a21";border.color:secret.activeFocus||root.demo?root.lime:"#37404c"
     Label{x:16;anchors.verticalCenter:parent.verticalCenter;visible:!secret.text.length;text:root.demo?"Preview only":"Enter password";color:"#8995a4"}
     TextInput{id:secret;x:16;width:parent.width-32;clip:true;anchors.verticalCenter:parent.verticalCenter;color:"white";font.pixelSize:18
       readOnly:root.demo;enabled:!root.busy;activeFocusOnTab:true;echoMode:TextInput.Password;onAccepted:root.submit()
       KeyNavigation.tab:signIn
     }
   }
   Button{id:signIn;y:268;width:parent.width;height:50;main:true;title:root.busy?"Signing in…":"Sign in     →";enabled:!root.busy;onClicked:root.submit()}
   Label{y:326;text:root.statusText;font.pixelSize:13;color:"#ffbb96";width:parent.width;wrapMode:Text.WordWrap}
 }
 Repeater {id:sessions;model:root.demo?null:sessionModel
   Item {visible:false;property string sessionName:model.name; Component.onCompleted:if(sessionModel.lastIndex<0 && model.file==="xfce.desktop")root.selected=index}
 }
 Button {
   visible:!root.locked;x:root.inset;anchors.bottom:parent.bottom;anchors.bottomMargin:root.small?12:root.height*0.062
   width:Math.min(195,root.width*0.34);title:root.demo?"XFCE  ·  X11":sessions.count && sessions.itemAt(root.selected)?sessions.itemAt(root.selected).sessionName.slice(0,19):"Session"
   onClicked:if (sessions.count>1)root.selected=(root.selected+1)%sessions.count
 }
 Row {visible:!root.locked && root.width>590;anchors.right:parent.right;anchors.rightMargin:root.inset;anchors.bottom:parent.bottom;anchors.bottomMargin:root.small?12:root.height*0.062;spacing:10
   Button {visible:root.demo || sddm.canReboot;title:root.power==="restart"?"Confirm":"Restart"
     onClicked:{if(root.demo)return;if(root.power==="restart")sddm.reboot();else{root.power="restart";cancelPower.restart()}}}
   Button {visible:root.demo || sddm.canPowerOff;title:root.power==="off"?"Confirm":"Shut down"
     onClicked:{if(root.demo)return;if(root.power==="off")sddm.powerOff();else{root.power="off";cancelPower.restart()}}}
 }
 Column {visible:root.locked;x:root.inset;anchors.verticalCenter:parent.verticalCenter;spacing:15
   Item {width:44;height:48
      Rectangle {x:9;y:1;width:26;height:32;radius:13;border.width:4;border.color:root.lime;color:"transparent"}
      Rectangle {x:2;y:19;width:40;height:29;radius:6;color:root.lime
        Rectangle {x:16;y:8;width:8;height:8;radius:4;color:"#090c10"}
        Rectangle {x:18;y:12;width:4;height:9;radius:2;color:"#090c10"}
      }
   }
   Label{text:"Locked";font.bold:true;font.pixelSize:Math.min(85,root.width*0.088);font.letterSpacing:-3}

 }
 Label{visible:root.locked;x:root.inset;anchors.bottom:parent.bottom;anchors.bottomMargin:root.height*0.074
   text:"Type your password and press Enter to unlock.";font.pixelSize:root.small?13:16;color:"#d4dae2"}
 Component.onCompleted:if(!demo){if(user.text.length)secret.forceActiveFocus();else user.forceActiveFocus()}
}

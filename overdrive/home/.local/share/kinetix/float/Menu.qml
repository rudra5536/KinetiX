import QtQuick 2.15
Rectangle {
 id: root; width: 494; height: 536; color:"#101317"; border.color:"#393f45";radius:15
 property string accent:"#c6ff00"
 property int tab:1
 property var items:[]
 property string message:""
 function refresh() {
    items=bridge.matches(input.text,tab)
    list.currentIndex=items.length ? 0 : -1
    list.positionViewAtBeginning()
    message=""
 }
 function launch(i) { if(i>=0 && i<items.length) message=bridge.launch(items[i].key) }
 Component.onCompleted: { refresh(); input.forceActiveFocus() }
 Image { x:21;y:16;width:32;height:32;source:logoUrl;fillMode:Image.PreserveAspectFit }
 Text { x:64;y:22;text:"OVERDRIVE";font.pixelSize:14;font.letterSpacing:2;font.bold:true;color:"#f6f8fa" }
 Text { anchors.right:parent.right;anchors.rightMargin:22;y:23;color:"#a4acb7";font.pixelSize:13;text:Qt.formatDate(new Date(),"ddd, d MMM") }
 Rectangle {
   x:20;y:61;width:454;height:44;radius:9;color:"#1c2229";border.color:input.activeFocus?"#91b331":"#424851"
   Rectangle{x:16;y:14;width:13;height:13;radius:7; color:"transparent"; border.width:2;border.color:root.accent}
   Rectangle{x:27;y:26;width:7;height:2;rotation:45;color:root.accent}
   Text {x:46;anchors.verticalCenter:parent.verticalCenter;text:"Search applications";visible:!input.text;color:"#9ca6b1";font.pixelSize:15}
   TextInput {
     id:input;x:46;width:360;clip:true;anchors.verticalCenter:parent.verticalCenter;focus:true;color:"white";font.pixelSize:15;selectionColor:root.accent;selectedTextColor:"black"
     onTextChanged:{root.tab=text.length?0:1;root.refresh()}
     Keys.onDownPressed:list.incrementCurrentIndex()
     Keys.onUpPressed:list.decrementCurrentIndex()
     Keys.onEscapePressed:{if(text.length) clear();else Qt.quit()}
     Keys.onTabPressed:{root.tab=(root.tab+1)%4;root.refresh()}
     onAccepted:root.launch(list.currentIndex)
   }
   Text {text:"×";font.pixelSize:22;visible:input.text.length>0; x:422;y:8;color:"#ccd3da";MouseArea{anchors.fill:parent;onClicked:input.clear()}}
 }
 Row {x:20;y:120;spacing:6
   Repeater {model:["All apps","Pinned","Games","Settings"]
    Rectangle {width:109;height:32;radius:7;color:root.tab===index?root.accent:cat.containsMouse?"#29313b":"#1c2229"
     Text {anchors.centerIn:parent;text:modelData;color:root.tab===index?"#111509":"#d2d8df";font.bold:true;font.pixelSize:12}
     MouseArea {id:cat;anchors.fill:parent;hoverEnabled:true;cursorShape:Qt.PointingHandCursor;onClicked:{root.tab=index;root.refresh();input.forceActiveFocus()}}
    }
   }
 }
 ListView {
   id:list;x:16;y:165;width:462;height:318;clip:true;model:root.items;keyNavigationWraps:true
   delegate:Rectangle{
     width:462;height:53;radius:9;color:index===list.currentIndex?"#252d35":hit.containsMouse?"#1a2026":"transparent"
     Rectangle {x:1;y:14;width:3;height:25;radius:2;color:root.accent;visible:index===list.currentIndex}
     Image {x:14;y:10;width:32;height:32;source:modelData.icon;fillMode:Image.PreserveAspectFit}
     Text {x:60;y:8;width:345;text:modelData.name;elide:Text.ElideRight;color:"#f5f7fa";font.pixelSize:14;font.bold:true;textFormat:Text.PlainText}
     Text {x:60;y:28;width:345;text:modelData.detail;elide:Text.ElideRight;color:"#a9b2bd";font.pixelSize:12;textFormat:Text.PlainText}
     MouseArea{id:hit;width:410;height:53;hoverEnabled:true;cursorShape:Qt.PointingHandCursor;onClicked:root.launch(index)}
     Text {x:410;width:50;height:53;horizontalAlignment:Text.AlignHCenter;verticalAlignment:Text.AlignVCenter; text:modelData.pin?"★":"☆";color:star.containsMouse||modelData.pin?root.accent:"#909ba6";font.pixelSize:22
       MouseArea{id:star;anchors.fill:parent;hoverEnabled:true;cursorShape:Qt.PointingHandCursor;onClicked:{var pos=list.contentY;bridge.toggle(modelData.key);root.refresh();list.contentY=Math.min(pos,Math.max(0,list.contentHeight-list.height));input.forceActiveFocus()}}
     }
   }
 }
 Text {anchors.centerIn:list;visible:!root.items.length;color:"#bbc4d0";font.pixelSize:14;text:input.text?"No matching apps":root.tab===1?"Open All apps and click a star to pin an app":root.tab===2?"No games installed in this desktop":"No apps here yet"}
 Rectangle{x:20;y:494;height:1;width:454;color:"#303740"}
 Text{x:22;y:508;width:448;elide:Text.ElideRight;text:root.message||"↑ ↓  Navigate       Enter  Open       Tab  Filter       Esc  Close";color:root.message?"#ffad80":"#abb6c2";font.pixelSize:12}
}

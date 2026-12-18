import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Dialogs
import QtQuick3D
Window {
    id: root
    width: 1100; height: 720; minimumWidth: 960; minimumHeight: 680
    visible: true; color: "#101519"; title: "Meridian  /  "+version
    property color mint: "#9df4c8"
    property bool playing: false
    property bool busy: false
    property bool phone: false
    property bool smoking: false
    property string sky: ""
    property real px: 0
    property real pz: 0
    property real yaw: 0
    property real pitch: -12
    property real phase: 0
    property real elapsed: 0
    property real speed: 0
    property var held: ({})
    property string status: "Без координат откроется демо-квартал"
    component Txt: Text { color: "#eaf1f3"; font.family: "Segoe UI"; font.pixelSize: 15; verticalAlignment: Text.AlignVCenter }
    component Btn: Button {
        id: b
        property bool active: false
        height: 44; implicitWidth: Math.max(92,contentItem.implicitWidth+32)
        background: Rectangle { radius: 14; color: b.down ? "#6dba9b" : b.active ? mint : b.hovered ? "#37494c" : "#263136" }
        contentItem: Txt { text: b.text; horizontalAlignment: Text.AlignHCenter; color: b.active ? "#10291d" : "#e4eceb"; font.bold: true }
    }
    component Field: TextField {
        id: field
        height: 48; width: 446; leftPadding: 16; color: "white"; placeholderTextColor: "#89999f"; font.pixelSize: 15
        background: Rectangle { radius: 13; color: "#1d272c"; border.color: field.activeFocus ? mint : "#354247" }
    }
    Connections {
        target: game
        function onError(s){busy=false;status=s}
        function onNotice(s){status=s}
    }
    onPlayingChanged: { busy=false; if(playing) keys.forceActiveFocus(); else {held={};phone=false;smoking=false} }
    onActiveChanged: if(!active) held={}
    FileDialog { id: picker; nameFilters: ["Panorama (*.jpg *.jpeg *.png)"]; onAccepted: picture.text=game.local(selectedFile) }
    Item {
        anchors.centerIn: parent; width: 908; height: 610; visible: !playing
        Txt { text: "M E R I D I A N    /    "+version; font.bold: true; font.letterSpacing: 2; color: mint }
        Txt { y: 41; text: "Куда отправимся?"; font.pixelSize: 42; font.bold: true }
        Txt { y: 110; text: "01   /   МЕСТО"; color: mint; font.bold: true }
        Field { id: loc; y: 144; placeholderText: "55.7539, 37.6208   или ссылка с @lat,lon" }
        Txt { y: 214; text: "Панорама 360°   ·   JPEG / PNG"; color: "#aec0c6" }
        Field { id: picture; y: 244; width: 332; placeholderText: "Путь или прямая HTTPS-ссылка" }
        Btn { x: 342; width: 104; y: 246; text: "Файл…"; onClicked: picker.open() }
        Rectangle {
            y: 317; width: 446; height: 166; radius: 21; clip: true; color: "#182d30"
            Canvas {
                anchors.fill: parent
                onPaint: {
                    let c=getContext("2d");c.reset()
                    c.translate(223,83);c.rotate(-.43)
                    for(let i=-6;i<7;i++)for(let j=-5;j<6;j++){
                        c.fillStyle=(i+j)%3===0?"#234144":"#2d4d4d"
                        c.fillRect(i*58+4,j*42+4,50,34)
                    }
                    c.strokeStyle="#92edc6";c.lineWidth=3;c.beginPath();c.moveTo(-300,42);c.lineTo(-58,42);c.lineTo(-58,0);c.lineTo(0,0);c.stroke()
                }
            }
            Rectangle { anchors.centerIn: parent; width: 25; height: 25; radius: 13; color: mint; border.width: 6; border.color: "#49796b" }
            Txt { x: 18; y: 132; text: "© OpenStreetMap contributors"; font.pixelSize: 12 }
        }
        Rectangle { x: 478; y: 110; height: 373; width: 1; color: "#344043" }
        Column {
            x: 511; y: 110; spacing: 15
            Txt { text: "02   /   ГРАФИКА"; color: mint; font.bold: true }
            Row {
                spacing: 8
                Repeater {
                    model: ["DirectX 11","DirectX 12","Vulkan"]
                    Btn { required property int index; required property string modelData
                        property string backend: ["d3d11","d3d12","vulkan"][index]
                        active: api===backend; text: modelData; enabled: !busy; onClicked: if(!active)game.change(backend)
                    }
                }
            }
            Txt { text: "Смена API перезапустит лаунчер"; color: "#91a4ab"; font.pixelSize: 13 }
            Txt { text: "Поле зрения     "+Math.round(fov.value)+"°" }
            Slider { id: fov; from: 45; to: 95; value: 66; width: 365 }
            Row {
                spacing: 8
                Btn { id: shadows; text: "Тени"; checkable: true; checked: true; active: checked }
                Btn { id: aa; text: "MSAA 4×"; checkable: true; active: checked }
                Btn { id: full; text: "Весь экран"; checkable: true; active: checked }
            }
            Btn { id: smooth; text: "Интерполяция движения"; checkable: true; checked: true; active: checked }
            Txt { text: "Промежуточные позы между шагами симуляции"; color: "#91a4ab"; font.pixelSize: 13 }
        }
        Txt { y: 511; width: 460; height: 70; text: status; wrapMode: Text.Wrap; color: "#bdcbd0" }
        Btn { x: 511; y: 514; width: 397; height: 61; active: true; enabled: !busy; text: busy?"Строим мир…":"Начать прогулку    →"; onClicked: { busy=true;status="Загрузка…";game.play(loc.text,picture.text,api) } }
        DropArea { anchors.fill: parent; onDropped: drop=>{if(drop.hasUrls)picture.text=game.local(drop.urls[0])||drop.urls[0]} }
    }
    visibility: playing && full.checked ? Window.FullScreen : Window.Windowed
    Loader { anchors.fill: parent; active: playing; sourceComponent: scene }
    Component {
        id: scene
        View3D {
            environment: SceneEnvironment {
                backgroundMode: sky ? SceneEnvironment.SkyBox : SceneEnvironment.Color
                clearColor: "#a6cde2"
                lightProbe: sky ? panorama : null
                antialiasingMode: aa.checked ? SceneEnvironment.MSAA : SceneEnvironment.NoAA
                antialiasingQuality: SceneEnvironment.High
            }
            Texture { id: panorama; source: sky }
            DirectionalLight { eulerRotation: Qt.vector3d(-48,-35,0); brightness: 1.65; ambientColor: "#9aa7be"; castsShadow: shadows.checked; shadowMapFar: 90; shadowMapQuality: Light.ShadowMapQualityHigh }
            Model { geometry: town; materials: PrincipledMaterial { vertexColorsEnabled: true; cullMode: Material.NoCulling; roughness: .95 } }
            Node {
                x: tick.rx; z: tick.rz; eulerRotation.y: yaw
                Walker { swing: Math.sin(tick.rphase)*speed; clock: elapsed; phone: root.phone; smoking: root.smoking }
                Node { y: 1.36; eulerRotation.x: pitch
                    PerspectiveCamera { z: tick.dist; clipNear: .04; clipFar: 620; fieldOfView: fov.value }
                }
            }
        }
    }
    Item {
        id: keys; anchors.fill: parent; visible: playing
        Keys.onPressed: e=>{
            if(e.isAutoRepeat)return
            held[e.key]=true
            if(e.key===Qt.Key_Escape)playing=false
            if(e.key===Qt.Key_P)phone=!phone
            if(e.key===Qt.Key_C)smoking=!smoking
            e.accepted=true
        }
        Keys.onReleased: e=>{if(!e.isAutoRepeat)held[e.key]=false}
        MouseArea {
            anchors.fill: parent; property real oldX; property real oldY
            onPressed: m=>{oldX=m.x;oldY=m.y}
            onPositionChanged: m=>{yaw-=(m.x-oldX)*.27;pitch=Math.max(-48,Math.min(14,pitch-(m.y-oldY)*.18));oldX=m.x;oldY=m.y}
        }
        Rectangle {
            x: 20; y: 20; width: 594; height: 43; radius: 14; color: "#d010191f"
            Txt { anchors.centerIn: parent; text: "WASD   шаг     Shift   бег     ЛКМ   обзор     P   телефон     C   курение     Esc   меню" }
        }
        Txt { x: 22; y: parent.height-34; text: "© OpenStreetMap contributors  /  openstreetmap.org/copyright"; style: Text.Outline; styleColor: "#333333" }
        Rectangle {
            visible: phone; anchors.right: parent.right; anchors.bottom: parent.bottom; anchors.margins: 34
            color: "#152530"; border.width: 6; border.color: "#090e13"; radius: 36; width: 255; height: 425
            Column {
                x: 24; y: 44; spacing: 23
                Txt { text: Qt.formatTime(new Date(Date.now()+elapsed*0),"hh:mm"); font.pixelSize: 43 }
                Txt { text: "MERIDIAN  /  GPS"; color: mint; font.bold: true }
                Txt { text: loc.text || "Демо-квартал"; width: 207; wrapMode: Text.WrapAnywhere; maximumLineCount: 3; elide: Text.ElideRight }
                Txt { text: "Восток    "+Math.round(px)+" м\nСевер      "+Math.round(-pz)+" м" }
                Txt { text: "Курс   "+((360-Math.round(yaw)%360)%360)+"°"; font.pixelSize: 24 }
                Txt { text: "P    Свернуть"; color: mint }
            }
        }
        FrameAnimation {
            id: tick; running: playing
            property real acc: 0
            property real rx; property real rz; property real rphase; property real dist: 3.8
            property real ox; property real oz; property real op
            onRunningChanged: if(running){ox=px;oz=pz;op=phase;acc=0}
            onTriggered: {
                let dt=Math.min(.1,frameTime), step=1/30
                elapsed+=dt;acc+=dt
                let key=k=>held[k]?1:0
                yaw+=(key(Qt.Key_Left)-key(Qt.Key_Right))*110*dt
                let a=yaw*Math.PI/180,s=Math.sin(a),c=Math.cos(a)
                let f=key(Qt.Key_W)-key(Qt.Key_S),r=key(Qt.Key_D)-key(Qt.Key_A),run=key(Qt.Key_Shift)
                while(acc>=step){
                    ox=px;oz=pz;op=phase
                    let d=(run?5.8:2)*step/Math.max(1,Math.hypot(f,r))
                    let x=px+(c*r-s*f)*d,z=pz-(c*f+s*r)*d
                    if(game.free(x,pz))px=x
                    if(game.free(px,z))pz=z
                    let moving=px!==ox||pz!==oz
                    speed+=((moving?(run?43:24):0)-speed)*.32
                    phase+=moving?(run?.42:.26):0;acc-=step
                }
                let t=smooth.checked?acc/step:1
                rx=ox+(px-ox)*t;rz=oz+(pz-oz)*t;rphase=op+(phase-op)*t
                let d=.18
                while(d<3.8 && game.free(rx+s*d,rz+c*d))d+=.22
                dist=Math.max(.12,d-.24)
            }
        }
    }
}

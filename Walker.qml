import QtQuick
import QtQuick3D
Node {
    id: man
    property real swing: 0
    property bool smoking: false
    property bool phone: false
    property real clock: 0
    PrincipledMaterial { id: fabric; vertexColorsEnabled: true; cullMode: Material.NoCulling; roughness: 0.87 }
    Model { geometry: torso; materials: [fabric] }
    Repeater3D {
        model: 2
        delegate: Node {
            required property int index
            property int sign: index*2-1
            Model { geometry: leg; materials: [fabric]; x: sign*.099; y: .85; eulerRotation.x: sign*man.swing }
            Model {
                geometry: arm; materials: [fabric]; x: sign*.232; y: 1.36
                eulerRotation.x: index && man.smoking ? 103+12*Math.sin(man.clock*2) : !index && man.phone ? 88 : -sign*man.swing*.69
                eulerRotation.z: index && man.smoking ? -16 : 0
                Behavior on eulerRotation.x { SmoothedAnimation { velocity: 360 } }
                Model {
                    visible: index && man.smoking
                    source: "#Cylinder"; y: -.66; z: -.07; scale: Qt.vector3d(.00012,.0011,.00012)
                    materials: PrincipledMaterial { baseColor: "#fff1df" }
                }
                Model {
                    visible: !index && man.phone
                    source: "#Cube"; y: -.65; z: -.095; scale: Qt.vector3d(.00085,.00013,.00165)
                    materials: PrincipledMaterial { baseColor: "#30e7c2" }
                }
            }
        }
    }
    Repeater3D {
        model: man.smoking ? 9 : 0
        delegate: Model {
            required property int index
            property real t: (man.clock*.6+index/9)%1
            source: "#Sphere"; x: .09+t*.16+Math.sin(t*10)*.04; y: 1.55+t*.91; z: -.63-t*.17
            scale: Qt.vector3d(1,1,1).times(.00032+.0016*t); opacity: .38*(1-t)
            materials: PrincipledMaterial { baseColor: "#dededf"; alphaMode: PrincipledMaterial.Blend }
        }
    }
}

package com.example.model

enum class JointId(val key: String, val label: String, val group: JointGroup) {
    PELVIS("pelvis", "Pelvis", JointGroup.TORSO),
    SPINE("spine", "Cintura", JointGroup.TORSO),
    CHEST("chest", "Torso / Pecho", JointGroup.TORSO),
    NECK("neck", "Cuello", JointGroup.TORSO),
    HEAD("head", "Cabeza", JointGroup.TORSO),
    L_SHOULDER("lShoulder", "Hombro Izq.", JointGroup.LEFT_ARM),
    L_ELBOW("lElbow", "Codo Izq.", JointGroup.LEFT_ARM),
    L_WRIST("lWrist", "Muñeca Izq.", JointGroup.LEFT_ARM),
    R_SHOULDER("rShoulder", "Hombro Der.", JointGroup.RIGHT_ARM),
    R_ELBOW("rElbow", "Codo Der.", JointGroup.RIGHT_ARM),
    R_WRIST("rWrist", "Muñeca Der.", JointGroup.RIGHT_ARM),
    L_HIP("lHip", "Muslo Izq.", JointGroup.LEFT_LEG),
    L_KNEE("lKnee", "Rodilla Izq.", JointGroup.LEFT_LEG),
    L_ANKLE("lAnkle", "Tobillo Izq.", JointGroup.LEFT_LEG),
    R_HIP("rHip", "Muslo Der.", JointGroup.RIGHT_LEG),
    R_KNEE("rKnee", "Rodilla Der.", JointGroup.RIGHT_LEG),
    R_ANKLE("rAnkle", "Tobillo Der.", JointGroup.RIGHT_LEG);

    companion object {
        fun fromKey(key: String): JointId? = entries.firstOrNull { it.key == key }
    }
}

enum class JointGroup(val label: String) {
    TORSO("Torso y Cabeza"), LEFT_ARM("Brazo Izq."), RIGHT_ARM("Brazo Der."),
    LEFT_LEG("Pierna Izq."), RIGHT_LEG("Pierna Der.")
}

data class EulerRotation(val x: Float = 0f, val y: Float = 0f, val z: Float = 0f)

enum class FigureStyle(val label: String) {
    MANNEQUIN("Clásico"), ATHLETIC("Atlético"), SLENDER("Estilizado"), HEROIC("Heroico");
    companion object {
        fun safeValueOf(raw: String): FigureStyle =
            entries.firstOrNull { it.name == raw } ?: MANNEQUIN
    }
}

data class BodyProportions(
    val heightScale: Float = 1.0f,
    val headScale: Float = 1.0f,
    val shoulderWidth: Float = 1.0f,
    val chestDepth: Float = 1.0f,
    val waistWidth: Float = 1.0f,
    val hipWidth: Float = 1.0f,
    val armLength: Float = 1.0f,
    val armThickness: Float = 1.0f,
    val legLength: Float = 1.0f,
    val legThickness: Float = 1.0f,
    val muscleDefinition: Float = 0.78f
)

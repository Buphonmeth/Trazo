package com.example.model

data class PosePreset(
    val id: String,
    val name: String,
    val subtitle: String,
    val rotations: Map<JointId, EulerRotation>
)

object PosePresets {
    val all: List<PosePreset> = listOf(
        PosePreset(
            id = "walking",
            name = "Caminata",
            subtitle = "Paso natural",
            rotations = mapOf(
                JointId.PELVIS to EulerRotation(4f, -10f, 0f),
                JointId.SPINE to EulerRotation(-4f, 6f, 0f),
                JointId.CHEST to EulerRotation(4f, 10f, 0f),
                JointId.NECK to EulerRotation(2f, -4f, 0f),
                JointId.HEAD to EulerRotation(4f, -10f, 0f),
                // Near (left) arm swings backward; far (right) arm reaches forward
                JointId.L_SHOULDER to EulerRotation(26f, -6f, 14f),
                JointId.L_ELBOW to EulerRotation(-18f, 0f, 0f),
                JointId.L_WRIST to EulerRotation(8f, 0f, 0f),
                JointId.R_SHOULDER to EulerRotation(-46f, 8f, -12f),
                JointId.R_ELBOW to EulerRotation(-28f, 0f, 0f),
                JointId.R_WRIST to EulerRotation(-10f, 0f, 0f),
                // Near (left) leg steps forward; far (right) leg pushes backward
                JointId.L_HIP to EulerRotation(-34f, 4f, 2f),
                JointId.L_KNEE to EulerRotation(8f, 0f, 0f),
                JointId.L_ANKLE to EulerRotation(24f, 0f, 0f),
                JointId.R_HIP to EulerRotation(32f, -4f, -2f),
                JointId.R_KNEE to EulerRotation(18f, 0f, 0f),
                JointId.R_ANKLE to EulerRotation(-12f, 0f, 0f)
            )
        ),
        PosePreset(
            id = "a_pose",
            name = "Pose A",
            subtitle = "Estudio neutro",
            rotations = mapOf(
                JointId.L_SHOULDER to EulerRotation(0f, 0f, 34f),
                JointId.R_SHOULDER to EulerRotation(0f, 0f, -34f),
                JointId.L_ELBOW to EulerRotation(-10f, 0f, 0f),
                JointId.R_ELBOW to EulerRotation(-10f, 0f, 0f),
                JointId.L_HIP to EulerRotation(0f, 0f, 5f),
                JointId.R_HIP to EulerRotation(0f, 0f, -5f)
            )
        ),
        PosePreset(
            id = "t_pose",
            name = "Pose T",
            subtitle = "Referencia rig",
            rotations = mapOf(
                JointId.L_SHOULDER to EulerRotation(0f, 0f, 88f),
                JointId.R_SHOULDER to EulerRotation(0f, 0f, -88f)
            )
        ),
        PosePreset(
            id = "contrapposto",
            name = "Contrapposto",
            subtitle = "Clásico escultura",
            rotations = mapOf(
                JointId.PELVIS to EulerRotation(2f, 8f, -6f),
                JointId.SPINE to EulerRotation(-2f, -6f, 4f),
                JointId.CHEST to EulerRotation(-3f, -8f, 5f),
                JointId.NECK to EulerRotation(4f, 6f, -2f),
                JointId.HEAD to EulerRotation(6f, 10f, -4f),
                JointId.L_SHOULDER to EulerRotation(6f, 6f, 22f),
                JointId.L_ELBOW to EulerRotation(-26f, 0f, -6f),
                JointId.R_SHOULDER to EulerRotation(-8f, -6f, -28f),
                JointId.R_ELBOW to EulerRotation(-42f, 10f, 8f),
                JointId.L_HIP to EulerRotation(-14f, 10f, 7f),
                JointId.L_KNEE to EulerRotation(24f, 0f, 0f),
                JointId.L_ANKLE to EulerRotation(-10f, 0f, 0f),
                JointId.R_HIP to EulerRotation(4f, -4f, -3f),
                JointId.R_KNEE to EulerRotation(4f, 0f, 0f)
            )
        ),
        PosePreset(
            id = "heroic",
            name = "Heroica",
            subtitle = "Postura firme",
            rotations = mapOf(
                JointId.PELVIS to EulerRotation(-4f, -8f, 0f),
                JointId.CHEST to EulerRotation(-6f, 10f, 0f),
                JointId.HEAD to EulerRotation(-6f, -8f, 0f),
                JointId.L_SHOULDER to EulerRotation(12f, -15f, 38f),
                JointId.L_ELBOW to EulerRotation(-75f, -18f, 0f),
                JointId.L_WRIST to EulerRotation(0f, 0f, -12f),
                JointId.R_SHOULDER to EulerRotation(10f, 15f, -38f),
                JointId.R_ELBOW to EulerRotation(-75f, 18f, 0f),
                JointId.R_WRIST to EulerRotation(0f, 0f, 12f),
                JointId.L_HIP to EulerRotation(-6f, 10f, 12f),
                JointId.L_KNEE to EulerRotation(8f, 0f, 0f),
                JointId.R_HIP to EulerRotation(6f, -10f, -12f),
                JointId.R_KNEE to EulerRotation(8f, 0f, 0f)
            )
        ),
        PosePreset(
            id = "running",
            name = "Carrera",
            subtitle = "Zancada dinámica",
            rotations = mapOf(
                JointId.PELVIS to EulerRotation(16f, 14f, 0f),
                JointId.SPINE to EulerRotation(10f, -10f, 0f),
                JointId.CHEST to EulerRotation(8f, -14f, 0f),
                JointId.NECK to EulerRotation(-10f, 8f, 0f),
                JointId.HEAD to EulerRotation(-12f, 12f, 0f),
                JointId.L_SHOULDER to EulerRotation(-58f, 0f, 18f),
                JointId.L_ELBOW to EulerRotation(-88f, 0f, 0f),
                JointId.R_SHOULDER to EulerRotation(48f, 0f, -18f),
                JointId.R_ELBOW to EulerRotation(-92f, 0f, 0f),
                JointId.L_HIP to EulerRotation(42f, 0f, 4f),
                JointId.L_KNEE to EulerRotation(58f, 0f, 0f),
                JointId.L_ANKLE to EulerRotation(18f, 0f, 0f),
                JointId.R_HIP to EulerRotation(-62f, 0f, -4f),
                JointId.R_KNEE to EulerRotation(72f, 0f, 0f),
                JointId.R_ANKLE to EulerRotation(14f, 0f, 0f)
            )
        ),
        PosePreset(
            id = "martial",
            name = "Acción",
            subtitle = "Guardia y patada",
            rotations = mapOf(
                JointId.PELVIS to EulerRotation(-8f, -34f, -6f),
                JointId.SPINE to EulerRotation(6f, 18f, 4f),
                JointId.CHEST to EulerRotation(8f, 22f, 4f),
                JointId.HEAD to EulerRotation(-4f, -12f, 0f),
                JointId.L_SHOULDER to EulerRotation(-65f, -20f, 30f),
                JointId.L_ELBOW to EulerRotation(-95f, 0f, 0f),
                JointId.R_SHOULDER to EulerRotation(-42f, 25f, -28f),
                JointId.R_ELBOW to EulerRotation(-105f, 0f, 0f),
                JointId.L_HIP to EulerRotation(-82f, 12f, 22f),
                JointId.L_KNEE to EulerRotation(22f, 0f, 0f),
                JointId.R_HIP to EulerRotation(12f, -12f, -8f),
                JointId.R_KNEE to EulerRotation(18f, 0f, 0f)
            )
        ),
        PosePreset(
            id = "seated",
            name = "Sentado",
            subtitle = "Postura relajada",
            rotations = mapOf(
                JointId.PELVIS to EulerRotation(-8f, 0f, 0f),
                JointId.SPINE to EulerRotation(10f, 0f, 0f),
                JointId.CHEST to EulerRotation(8f, -6f, 0f),
                JointId.HEAD to EulerRotation(6f, 8f, 0f),
                JointId.L_SHOULDER to EulerRotation(-24f, 0f, 18f),
                JointId.L_ELBOW to EulerRotation(-56f, 18f, 0f),
                JointId.R_SHOULDER to EulerRotation(-28f, 0f, -18f),
                JointId.R_ELBOW to EulerRotation(-52f, -18f, 0f),
                JointId.L_HIP to EulerRotation(-84f, 8f, 8f),
                JointId.L_KNEE to EulerRotation(88f, 0f, 0f),
                JointId.L_ANKLE to EulerRotation(6f, 0f, 0f),
                JointId.R_HIP to EulerRotation(-84f, -8f, -8f),
                JointId.R_KNEE to EulerRotation(88f, 0f, 0f),
                JointId.R_ANKLE to EulerRotation(6f, 0f, 0f)
            )
        ),
        PosePreset(
            id = "thinking",
            name = "Pensador",
            subtitle = "Estudio expresivo",
            rotations = mapOf(
                JointId.PELVIS to EulerRotation(-6f, 6f, 0f),
                JointId.SPINE to EulerRotation(18f, -4f, 0f),
                JointId.CHEST to EulerRotation(16f, -6f, 0f),
                JointId.NECK to EulerRotation(12f, 0f, 0f),
                JointId.HEAD to EulerRotation(18f, -8f, 6f),
                JointId.R_SHOULDER to EulerRotation(-72f, 16f, -14f),
                JointId.R_ELBOW to EulerRotation(-118f, -10f, 0f),
                JointId.R_WRIST to EulerRotation(14f, 0f, 0f),
                JointId.L_SHOULDER to EulerRotation(-36f, -12f, 18f),
                JointId.L_ELBOW to EulerRotation(-64f, 22f, 0f),
                JointId.L_HIP to EulerRotation(-76f, 8f, 8f),
                JointId.L_KNEE to EulerRotation(96f, 0f, 0f),
                JointId.R_HIP to EulerRotation(-82f, -6f, -8f),
                JointId.R_KNEE to EulerRotation(94f, 0f, 0f)
            )
        )
    )

    fun byId(id: String): PosePreset = all.firstOrNull { it.id == id } ?: all.first()
}

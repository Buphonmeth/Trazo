package com.example.engine3d

import com.example.model.BodyProportions
import com.example.model.EulerRotation
import com.example.model.JointId

data class TransformedPart(
    val groupName: String,
    val jointId: JointId,
    val mesh: MeshData,
    val modelMatrix: FloatArray
)

/**
 * Articulated 17-joint hierarchical 3D real human rig.
 * Shared identically between OpenGL ES 2.0 renderer and Wavefront .OBJ exporter.
 */
object HumanRig {

    fun buildParts(
        proportions: BodyProportions,
        rotations: Map<JointId, EulerRotation>
    ): List<TransformedPart> =
        AnatomicalHumanBuilder.buildSkinnedParts(proportions, rotations)
}

package com.example.engine3d

import android.opengl.Matrix
import com.example.model.BodyProportions
import com.example.model.EulerRotation
import com.example.model.JointId
import java.util.Locale
import kotlin.math.sqrt

object ObjExporter {

    fun generateObj(
        projectName: String,
        proportions: BodyProportions,
        jointRotations: Map<JointId, EulerRotation>
    ): String {
        val parts = HumanRig.buildParts(proportions, jointRotations)
        val sb = StringBuilder(128 * 1024)
        sb.append("# Forma 3D - Wavefront OBJ Export\n")
        sb.append("# Proyecto: ").append(projectName.replace("\n", " ")).append('\n')
        sb.append("# Grupos anatomicos: ").append(parts.size).append('\n')

        var vertexOffset = 1
        var normalOffset = 1

        val invMat = FloatArray(16)
        val inVec = FloatArray(4)
        val outVec = FloatArray(4)

        for (part in parts) {
            val mesh = part.mesh
            val m = part.modelMatrix
            val hasInverse = Matrix.invertM(invMat, 0, m, 0)

            sb.append("\no ").append(part.groupName).append('\n')

            val vCount = mesh.vertices.size / 3
            for (i in 0 until vCount) {
                val base = i * 3
                inVec[0] = mesh.vertices[base]
                inVec[1] = mesh.vertices[base + 1]
                inVec[2] = mesh.vertices[base + 2]
                inVec[3] = 1f
                Matrix.multiplyMV(outVec, 0, m, 0, inVec, 0)
                sb.append("v ")
                    .append(fmt(outVec[0])).append(' ')
                    .append(fmt(outVec[1])).append(' ')
                    .append(fmt(outVec[2])).append('\n')
            }

            for (i in 0 until vCount) {
                val base = i * 3
                val nx = mesh.normals[base]
                val ny = mesh.normals[base + 1]
                val nz = mesh.normals[base + 2]

                var tnx: Float
                var tny: Float
                var tnz: Float
                if (hasInverse) {
                    // Transpose of inverse upper-3x3: row j becomes column j
                    tnx = invMat[0] * nx + invMat[1] * ny + invMat[2] * nz
                    tny = invMat[4] * nx + invMat[5] * ny + invMat[6] * nz
                    tnz = invMat[8] * nx + invMat[9] * ny + invMat[10] * nz
                } else {
                    tnx = m[0] * nx + m[4] * ny + m[8] * nz
                    tny = m[1] * nx + m[5] * ny + m[9] * nz
                    tnz = m[2] * nx + m[6] * ny + m[10] * nz
                }
                val len = sqrt(tnx * tnx + tny * tny + tnz * tnz).coerceAtLeast(0.0001f)
                sb.append("vn ")
                    .append(fmt(tnx / len)).append(' ')
                    .append(fmt(tny / len)).append(' ')
                    .append(fmt(tnz / len)).append('\n')
            }

            val indices = mesh.indices
            var i = 0
            while (i < indices.size) {
                val v1 = (indices[i].toInt() and 0xFFFF) + vertexOffset
                val v2 = (indices[i + 1].toInt() and 0xFFFF) + vertexOffset
                val v3 = (indices[i + 2].toInt() and 0xFFFF) + vertexOffset
                val n1 = (indices[i].toInt() and 0xFFFF) + normalOffset
                val n2 = (indices[i + 1].toInt() and 0xFFFF) + normalOffset
                val n3 = (indices[i + 2].toInt() and 0xFFFF) + normalOffset
                sb.append("f ")
                    .append(v1).append("//").append(n1).append(' ')
                    .append(v2).append("//").append(n2).append(' ')
                    .append(v3).append("//").append(n3).append('\n')
                i += 3
            }

            vertexOffset += vCount
            normalOffset += vCount
        }

        return sb.toString()
    }

    private fun fmt(value: Float): String =
        String.format(Locale.US, "%.5f", value)
}

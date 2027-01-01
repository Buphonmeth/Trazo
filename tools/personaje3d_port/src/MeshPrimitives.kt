package com.example.engine3d

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.sqrt

data class MeshData(
    val name: String,
    val vertices: FloatArray,
    val normals: FloatArray,
    val indices: ShortArray
)

object MeshPrimitives {

    fun createEllipsoid(
        name: String,
        rx: Float,
        ry: Float,
        rz: Float,
        centerY: Float = 0f,
        slices: Int = 20,
        stacks: Int = 12
    ): MeshData {
        val verts = ArrayList<Float>((slices + 1) * (stacks + 1) * 3)
        val norms = ArrayList<Float>((slices + 1) * (stacks + 1) * 3)
        val inds = ArrayList<Short>(slices * stacks * 6)

        for (i in 0..stacks) {
            val v = i.toFloat() / stacks
            val phi = v * PI.toFloat()
            val sinPhi = sin(phi)
            val cosPhi = cos(phi)

            for (j in 0..slices) {
                val u = j.toFloat() / slices
                val theta = u * (2f * PI.toFloat())
                val sinTheta = sin(theta)
                val cosTheta = cos(theta)

                val nx = sinPhi * cosTheta
                val ny = cosPhi
                val nz = sinPhi * sinTheta

                verts.add(nx * rx)
                verts.add(ny * ry + centerY)
                verts.add(nz * rz)

                // Inverse-radius normal for ellipsoid
                val inx = nx / rx.coerceAtLeast(0.001f)
                val iny = ny / ry.coerceAtLeast(0.001f)
                val inz = nz / rz.coerceAtLeast(0.001f)
                val len = sqrt(inx * inx + iny * iny + inz * inz).coerceAtLeast(0.0001f)
                norms.add(inx / len)
                norms.add(iny / len)
                norms.add(inz / len)
            }
        }

        val stride = slices + 1
        for (i in 0 until stacks) {
            for (j in 0 until slices) {
                val a = (i * stride + j).toShort()
                val b = ((i + 1) * stride + j).toShort()
                val c = ((i + 1) * stride + (j + 1)).toShort()
                val d = (i * stride + (j + 1)).toShort()
                inds.add(a); inds.add(d); inds.add(b)
                inds.add(b); inds.add(d); inds.add(c)
            }
        }

        return MeshData(
            name = name,
            vertices = verts.toFloatArray(),
            normals = norms.toFloatArray(),
            indices = inds.toShortArray()
        )
    }

    /**
     * Sculpted mannequin head with cranium, jawline taper, chin, and subtle nose bridge ridge
     * facing +Z so head orientation is unmistakably readable.
     */
    fun createSculptedHead(
        name: String,
        rx: Float,
        ry: Float,
        rz: Float,
        centerY: Float,
        slices: Int = 24,
        stacks: Int = 16
    ): MeshData {
        val verts = FloatArray((slices + 1) * (stacks + 1) * 3)
        val inds = ArrayList<Short>(slices * stacks * 6)

        var idx = 0
        for (i in 0..stacks) {
            val v = i.toFloat() / stacks
            val phi = v * PI.toFloat()
            val sinPhi = sin(phi)
            val cosPhi = cos(phi) // +1 top of head, -1 chin

            // Taper lower half toward jaw/chin
            val jawTaperX = if (cosPhi < 0f) 1f + cosPhi * 0.34f else 1f
            val jawTaperZ = if (cosPhi < -0.15f) 1f + (cosPhi + 0.15f) * 0.25f else 1f

            for (j in 0..slices) {
                val u = j.toFloat() / slices
                val theta = u * (2f * PI.toFloat())
                val sinTheta = sin(theta)
                val cosTheta = cos(theta)

                // +Z corresponds to sinTheta = 1 (theta = PI/2)
                var x = sinPhi * cosTheta * rx * jawTaperX
                var y = cosPhi * ry + centerY
                var z = sinPhi * sinTheta * rz * jawTaperZ

                // Flatten face plane subtly and add nose bridge ridge on +Z
                if (sinTheta > 0.25f && cosPhi < 0.35f && cosPhi > -0.75f) {
                    val frontness = ((sinTheta - 0.25f) / 0.75f).coerceIn(0f, 1f)
                    val centerStrip = (1f - kotlin.math.abs(cosTheta) * 4.5f).coerceIn(0f, 1f)
                    val noseProfile = (1f - kotlin.math.abs(cosPhi + 0.08f) * 3.0f).coerceIn(0f, 1f)
                    z += frontness * centerStrip * noseProfile * rz * 0.16f
                    // Slight brow ridge
                    val browProfile = (1f - kotlin.math.abs(cosPhi - 0.22f) * 5.0f).coerceIn(0f, 1f)
                    z += frontness * browProfile * rz * 0.04f
                }

                // Chin protrusion
                if (sinTheta > 0.4f && cosPhi < -0.65f) {
                    z += (-cosPhi - 0.65f) * sinTheta * rz * 0.14f
                }

                verts[idx++] = x
                verts[idx++] = y
                verts[idx++] = z
            }
        }

        val stride = slices + 1
        for (i in 0 until stacks) {
            for (j in 0 until slices) {
                val a = (i * stride + j).toShort()
                val b = ((i + 1) * stride + j).toShort()
                val c = ((i + 1) * stride + (j + 1)).toShort()
                val d = (i * stride + (j + 1)).toShort()
                inds.add(a); inds.add(b); inds.add(d)
                inds.add(b); inds.add(c); inds.add(d)
            }
        }

        val indArray = inds.toShortArray()
        return MeshData(
            name = name,
            vertices = verts,
            normals = computeSmoothNormals(verts, indArray),
            indices = indArray
        )
    }

    /**
     * Smooth tapered capsule / organic limb segment extending from yStart to yEnd.
     * Supports muscle bulge (bellyFactor) and rounded endcaps.
     */
    fun createTaperedLimb(
        name: String,
        yStart: Float,
        yEnd: Float,
        startRx: Float,
        startRz: Float,
        endRx: Float,
        endRz: Float,
        bellyFactor: Float = 1.08f,
        bellyAt: Float = 0.35f,
        zOffsetEnd: Float = 0f,
        slices: Int = 20,
        stacks: Int = 14
    ): MeshData {
        val verts = FloatArray((slices + 1) * (stacks + 1) * 3)
        val inds = ArrayList<Short>(slices * stacks * 6)
        val dir = if (yEnd >= yStart) 1f else -1f
        val length = kotlin.math.abs(yEnd - yStart)

        var idx = 0
        for (i in 0..stacks) {
            val t = i.toFloat() / stacks // 0 = start, 1 = end
            // Rounded cap profile at very ends
            val capScale = when {
                t < 0.08f -> sin((t / 0.08f) * (PI.toFloat() * 0.5f)).pow(0.45f)
                t > 0.92f -> sin(((1f - t) / 0.08f) * (PI.toFloat() * 0.5f)).pow(0.45f)
                else -> 1f
            }

            // Smooth interpolation + muscle belly curve
            val baseRx = startRx + (endRx - startRx) * t
            val baseRz = startRz + (endRz - startRz) * t
            val bellyDist = ((t - bellyAt) / 0.4f).coerceIn(-1f, 1f)
            val belly = 1f + (bellyFactor - 1f) * (1f - bellyDist * bellyDist)

            val rx = (baseRx * belly * capScale).coerceAtLeast(0.001f)
            val rz = (baseRz * belly * capScale).coerceAtLeast(0.001f)
            val y = yStart + dir * length * t
            val zShift = zOffsetEnd * t

            for (j in 0..slices) {
                val u = j.toFloat() / slices
                val theta = u * 2f * PI.toFloat()
                verts[idx++] = cos(theta) * rx
                verts[idx++] = y
                verts[idx++] = sin(theta) * rz + zShift
            }
        }

        val stride = slices + 1
        for (i in 0 until stacks) {
            for (j in 0 until slices) {
                val a = (i * stride + j).toShort()
                val b = ((i + 1) * stride + j).toShort()
                val c = ((i + 1) * stride + (j + 1)).toShort()
                val d = (i * stride + (j + 1)).toShort()
                if (dir > 0f) {
                    inds.add(a); inds.add(b); inds.add(d)
                    inds.add(b); inds.add(c); inds.add(d)
                } else {
                    inds.add(a); inds.add(d); inds.add(b)
                    inds.add(b); inds.add(d); inds.add(c)
                }
            }
        }

        val indArray = inds.toShortArray()
        return MeshData(
            name = name,
            vertices = verts,
            normals = computeSmoothNormals(verts, indArray),
            indices = indArray
        )
    }

    fun computeSmoothNormals(vertices: FloatArray, indices: ShortArray): FloatArray {
        val normals = FloatArray(vertices.size)
        var i = 0
        while (i < indices.size) {
            val i0 = indices[i].toInt() * 3
            val i1 = indices[i + 1].toInt() * 3
            val i2 = indices[i + 2].toInt() * 3

            val ax = vertices[i0]; val ay = vertices[i0 + 1]; val az = vertices[i0 + 2]
            val bx = vertices[i1]; val by = vertices[i1 + 1]; val bz = vertices[i1 + 2]
            val cx = vertices[i2]; val cy = vertices[i2 + 1]; val cz = vertices[i2 + 2]

            val abx = bx - ax; val aby = by - ay; val abz = bz - az
            val acx = cx - ax; val acy = cy - ay; val acz = cz - az

            val nx = aby * acz - abz * acy
            val ny = abz * acx - abx * acz
            val nz = abx * acy - aby * acx

            normals[i0] += nx; normals[i0 + 1] += ny; normals[i0 + 2] += nz
            normals[i1] += nx; normals[i1 + 1] += ny; normals[i1 + 2] += nz
            normals[i2] += nx; normals[i2 + 1] += ny; normals[i2 + 2] += nz
            i += 3
        }

        var v = 0
        while (v < normals.size) {
            val nx = normals[v]
            val ny = normals[v + 1]
            val nz = normals[v + 2]
            val len = sqrt(nx * nx + ny * ny + nz * nz)
            if (len > 0.00001f) {
                normals[v] = nx / len
                normals[v + 1] = ny / len
                normals[v + 2] = nz / len
            } else {
                normals[v + 1] = 1f
            }
            v += 3
        }
        return normals
    }
}

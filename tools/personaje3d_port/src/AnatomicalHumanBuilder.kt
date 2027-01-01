package com.example.engine3d

import android.opengl.Matrix
import com.example.model.BodyProportions
import com.example.model.EulerRotation
import com.example.model.JointId
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * Generates a continuous, anatomically sculpted, linear-blend-skinned 3D human figure.
 * Replaces segmented mannequin capsules/ball-joints with organic human musculature,
 * facial anatomy, hands with thumbs, sculpted calves/feet, and smooth joint deformation.
 */
object AnatomicalHumanBuilder {

    private class SkinnedMeshTemplate(
        val groupName: String,
        val primaryJoint: JointId,
        val bindVertices: FloatArray,
        val indices: ShortArray,
        val bone0: IntArray,
        val bone1: IntArray,
        val weight0: FloatArray,
        val weight1: FloatArray
    )

    private fun smoothstep(edge0: Float, edge1: Float, x: Float): Float {
        val t = ((x - edge0) / (edge1 - edge0)).coerceIn(0f, 1f)
        return t * t * (3f - 2f * t)
    }

    data class CanonBounds(
        val topY: Float,
        val bottomY: Float,
        val headHeight: Float,
        val headCount: Float
    )

    fun computeNeutralCanonBounds(proportions: BodyProportions): CanonBounds {
        val hScale = proportions.heightScale
        val headS = proportions.headScale
        val legL = proportions.legLength

        val footH = 0.068f
        val shinLen = 0.405f * legL
        val thighLen = 0.415f * legL
        val pelvisH = 0.145f
        val spineLen = 0.155f
        val chestLen = 0.255f
        val neckLen = 0.085f
        val headH = 0.225f * headS

        val totalLower = footH + shinLen + thighLen
        val totalUpper = pelvisH + spineLen + chestLen + neckLen + headH
        val pelvisBindY = (totalLower - totalUpper) * 0.5f

        val spineBindY = pelvisBindY + pelvisH * 0.90f
        val chestBindY = spineBindY + spineLen * 0.92f
        val neckBindY = chestBindY + chestLen * 0.94f
        val headBindY = neckBindY + neckLen * 0.85f

        val topY = (headBindY + headH) * hScale
        val bottomY = (pelvisBindY + 0.015f - thighLen - shinLen - footH) * hScale
        val scaledHeadH = (headH * hScale).coerceAtLeast(0.05f)
        return CanonBounds(
            topY = topY,
            bottomY = bottomY,
            headHeight = scaledHeadH,
            headCount = (topY - bottomY) / scaledHeadH
        )
    }

    fun buildSkinnedParts(
        proportions: BodyProportions,
        rotations: Map<JointId, EulerRotation>
    ): List<TransformedPart> {
        val hScale = proportions.heightScale
        val headS = proportions.headScale
        val shW = proportions.shoulderWidth
        val chD = proportions.chestDepth
        val waW = proportions.waistWidth
        val hipW = proportions.hipWidth
        val armL = proportions.armLength
        val armT = proportions.armThickness
        val legL = proportions.legLength
        val legT = proportions.legThickness
        val muscle = proportions.muscleDefinition.coerceIn(0f, 1.5f)

        // Skeleton dimensions (standing height ~1.76m before heightScale)
        val footH = 0.068f
        val shinLen = 0.405f * legL
        val thighLen = 0.415f * legL
        val pelvisH = 0.145f
        val spineLen = 0.155f
        val chestLen = 0.255f
        val neckLen = 0.085f
        val headH = 0.225f * headS

        val upperArmLen = 0.285f * armL
        val forearmLen = 0.245f * armL

        val hipX = 0.102f * hipW
        val shoulderX = 0.198f * shW

        // Center vertically around Y=0
        val totalLower = footH + shinLen + thighLen
        val totalUpper = pelvisH + spineLen + chestLen + neckLen + headH
        val pelvisBindY = (totalLower - totalUpper) * 0.5f

        val spineBindY = pelvisBindY + pelvisH * 0.90f
        val chestBindY = spineBindY + spineLen * 0.92f
        val neckBindY = chestBindY + chestLen * 0.94f
        val headBindY = neckBindY + neckLen * 0.85f

        val shoulderBindY = chestBindY + chestLen * 0.85f

        // Compute bind-pose joint world positions (no rotations)
        val bindPos = Array(JointId.entries.size) { FloatArray(3) }
        fun setBind(j: JointId, x: Float, y: Float, z: Float) {
            bindPos[j.ordinal][0] = x
            bindPos[j.ordinal][1] = y
            bindPos[j.ordinal][2] = z
        }

        setBind(JointId.PELVIS, 0f, pelvisBindY, 0f)
        setBind(JointId.SPINE, 0f, spineBindY, 0f)
        setBind(JointId.CHEST, 0f, chestBindY, 0f)
        setBind(JointId.NECK, 0f, neckBindY, 0f)
        setBind(JointId.HEAD, 0f, headBindY, 0.008f)

        setBind(JointId.L_SHOULDER, shoulderX, shoulderBindY, -0.008f)
        setBind(JointId.L_ELBOW, shoulderX, shoulderBindY - upperArmLen, -0.008f)
        setBind(JointId.L_WRIST, shoulderX, shoulderBindY - upperArmLen - forearmLen, -0.008f)

        setBind(JointId.R_SHOULDER, -shoulderX, shoulderBindY, -0.008f)
        setBind(JointId.R_ELBOW, -shoulderX, shoulderBindY - upperArmLen, -0.008f)
        setBind(JointId.R_WRIST, -shoulderX, shoulderBindY - upperArmLen - forearmLen, -0.008f)

        setBind(JointId.L_HIP, hipX, pelvisBindY + 0.015f, 0f)
        setBind(JointId.L_KNEE, hipX, pelvisBindY + 0.015f - thighLen, 0f)
        setBind(JointId.L_ANKLE, hipX, pelvisBindY + 0.015f - thighLen - shinLen, 0f)

        setBind(JointId.R_HIP, -hipX, pelvisBindY + 0.015f, 0f)
        setBind(JointId.R_KNEE, -hipX, pelvisBindY + 0.015f - thighLen, 0f)
        setBind(JointId.R_ANKLE, -hipX, pelvisBindY + 0.015f - thighLen - shinLen, 0f)

        // Compute posed world matrices for all 17 joints
        val worldMats = Array(JointId.entries.size) { FloatArray(16) }
        fun rotFor(j: JointId): EulerRotation = rotations[j] ?: EulerRotation()

        fun buildChildMatrix(parent: FloatArray, joint: JointId, parentJoint: JointId?): FloatArray {
            val bp = bindPos[joint.ordinal]
            val pbp = if (parentJoint != null) bindPos[parentJoint.ordinal] else floatArrayOf(0f, 0f, 0f)
            val tx = bp[0] - pbp[0]
            val ty = bp[1] - pbp[1]
            val tz = bp[2] - pbp[2]
            val rot = rotFor(joint)

            val local = FloatArray(16)
            Matrix.setIdentityM(local, 0)
            Matrix.translateM(local, 0, tx, ty, tz)
            if (rot.y != 0f) Matrix.rotateM(local, 0, rot.y, 0f, 1f, 0f)
            if (rot.x != 0f) Matrix.rotateM(local, 0, rot.x, 1f, 0f, 0f)
            if (rot.z != 0f) Matrix.rotateM(local, 0, rot.z, 0f, 0f, 1f)

            val res = FloatArray(16)
            Matrix.multiplyMM(res, 0, parent, 0, local, 0)
            worldMats[joint.ordinal] = res
            return res
        }

        val rootMat = FloatArray(16)
        Matrix.setIdentityM(rootMat, 0)
        Matrix.scaleM(rootMat, 0, hScale, hScale, hScale)

        val pelvisM = buildChildMatrix(rootMat, JointId.PELVIS, null)
        val spineM = buildChildMatrix(pelvisM, JointId.SPINE, JointId.PELVIS)
        val chestM = buildChildMatrix(spineM, JointId.CHEST, JointId.SPINE)
        val neckM = buildChildMatrix(chestM, JointId.NECK, JointId.CHEST)
        buildChildMatrix(neckM, JointId.HEAD, JointId.NECK)

        val lShM = buildChildMatrix(chestM, JointId.L_SHOULDER, JointId.CHEST)
        val lElM = buildChildMatrix(lShM, JointId.L_ELBOW, JointId.L_SHOULDER)
        buildChildMatrix(lElM, JointId.L_WRIST, JointId.L_ELBOW)

        val rShM = buildChildMatrix(chestM, JointId.R_SHOULDER, JointId.CHEST)
        val rElM = buildChildMatrix(rShM, JointId.R_ELBOW, JointId.R_SHOULDER)
        buildChildMatrix(rElM, JointId.R_WRIST, JointId.R_ELBOW)

        val lHipM = buildChildMatrix(pelvisM, JointId.L_HIP, JointId.PELVIS)
        val lKneeM = buildChildMatrix(lHipM, JointId.L_KNEE, JointId.L_HIP)
        buildChildMatrix(lKneeM, JointId.L_ANKLE, JointId.L_KNEE)

        val rHipM = buildChildMatrix(pelvisM, JointId.R_HIP, JointId.PELVIS)
        val rKneeM = buildChildMatrix(rHipM, JointId.R_KNEE, JointId.R_HIP)
        buildChildMatrix(rKneeM, JointId.R_ANKLE, JointId.R_KNEE)

        // Skinning matrices: M_skin[j] = worldMats[j] * translate(-bindPos[j])
        val skinMats = Array(JointId.entries.size) { jIdx ->
            val invBind = FloatArray(16)
            Matrix.setIdentityM(invBind, 0)
            Matrix.translateM(invBind, 0, -bindPos[jIdx][0], -bindPos[jIdx][1], -bindPos[jIdx][2])
            val res = FloatArray(16)
            Matrix.multiplyMM(res, 0, worldMats[jIdx], 0, invBind, 0)
            res
        }

        // Build continuous anatomical mesh templates in bind pose
        val templates = ArrayList<SkinnedMeshTemplate>(9)
        templates.add(
            buildTorsoAndHead(
                bindPos = bindPos,
                headS = headS,
                shW = shW,
                chD = chD,
                waW = waW,
                hipW = hipW,
                headH = headH,
                muscle = muscle
            )
        )
        templates.add(buildEar(isLeft = true, bindPos = bindPos, headS = headS, headH = headH))
        templates.add(buildEar(isLeft = false, bindPos = bindPos, headS = headS, headH = headH))
        templates.add(buildArm(isLeft = true, bindPos = bindPos, armL = armL, armT = armT, shW = shW, muscle = muscle))
        templates.add(buildArm(isLeft = false, bindPos = bindPos, armL = armL, armT = armT, shW = shW, muscle = muscle))
        templates.add(buildThumb(isLeft = true, bindPos = bindPos, armL = armL, armT = armT))
        templates.add(buildThumb(isLeft = false, bindPos = bindPos, armL = armL, armT = armT))
        templates.add(buildLeg(isLeft = true, bindPos = bindPos, legT = legT, hipW = hipW, chD = chD, muscle = muscle))
        templates.add(buildLeg(isLeft = false, bindPos = bindPos, legT = legT, hipW = hipW, chD = chD, muscle = muscle))

        val identity = FloatArray(16).also { Matrix.setIdentityM(it, 0) }
        return templates.map { tmpl ->
            val vCount = tmpl.bindVertices.size / 3
            val outVerts = FloatArray(tmpl.bindVertices.size)
            for (i in 0 until vCount) {
                val base = i * 3
                val vx = tmpl.bindVertices[base]
                val vy = tmpl.bindVertices[base + 1]
                val vz = tmpl.bindVertices[base + 2]

                val m0 = skinMats[tmpl.bone0[i]]
                val w0 = tmpl.weight0[i]
                val m1 = skinMats[tmpl.bone1[i]]
                val w1 = tmpl.weight1[i]

                val x0 = m0[0] * vx + m0[4] * vy + m0[8] * vz + m0[12]
                val y0 = m0[1] * vx + m0[5] * vy + m0[9] * vz + m0[13]
                val z0 = m0[2] * vx + m0[6] * vy + m0[10] * vz + m0[14]

                if (w1 > 0.0001f) {
                    val x1 = m1[0] * vx + m1[4] * vy + m1[8] * vz + m1[12]
                    val y1 = m1[1] * vx + m1[5] * vy + m1[9] * vz + m1[13]
                    val z1 = m1[2] * vx + m1[6] * vy + m1[10] * vz + m1[14]
                    outVerts[base] = x0 * w0 + x1 * w1
                    outVerts[base + 1] = y0 * w0 + y1 * w1
                    outVerts[base + 2] = z0 * w0 + z1 * w1
                } else {
                    outVerts[base] = x0
                    outVerts[base + 1] = y0
                    outVerts[base + 2] = z0
                }
            }

            val normals = MeshPrimitives.computeSmoothNormals(outVerts, tmpl.indices)
            TransformedPart(
                groupName = tmpl.groupName,
                jointId = tmpl.primaryJoint,
                mesh = MeshData(
                    name = tmpl.groupName,
                    vertices = outVerts,
                    normals = normals,
                    indices = tmpl.indices
                ),
                modelMatrix = identity
            )
        }
    }

    /**
     * Continuous high-detail sculpted torso + neck + Loomis-proportioned head & facial anatomy.
     */
    private fun buildTorsoAndHead(
        bindPos: Array<FloatArray>,
        headS: Float,
        shW: Float,
        chD: Float,
        waW: Float,
        hipW: Float,
        headH: Float,
        muscle: Float
    ): SkinnedMeshTemplate {
        val pelvisY = bindPos[JointId.PELVIS.ordinal][1]
        val spineY = bindPos[JointId.SPINE.ordinal][1]
        val chestY = bindPos[JointId.CHEST.ordinal][1]
        val neckY = bindPos[JointId.NECK.ordinal][1]
        val headY = bindPos[JointId.HEAD.ordinal][1]
        val shoulderY = bindPos[JointId.L_SHOULDER.ordinal][1]
        val topOfHeadY = headY + headH

        val yBottom = pelvisY - 0.048f
        val slices = 56
        val stacks = 104

        val vCount = (slices + 1) * (stacks + 1)
        val verts = FloatArray(vCount * 3)
        val b0 = IntArray(vCount)
        val b1 = IntArray(vCount)
        val w0 = FloatArray(vCount)
        val w1 = FloatArray(vCount)

        val totalSpan = (topOfHeadY - yBottom).coerceAtLeast(0.5f)
        fun normY(y: Float) = ((y - yBottom) / totalSpan).coerceIn(0f, 1f)

        val tPelvisMid = normY(pelvisY + 0.04f)
        val tWaist = normY(spineY + 0.03f)
        val tChestMid = normY(chestY + 0.14f)
        val tShoulder = normY(shoulderY)
        val tNeckBase = normY(neckY)
        val tChin = normY(headY + 0.008f)
        val tMouth = normY(headY + headH * 0.25f)
        val tNoseBase = normY(headY + headH * 0.35f)
        val tNoseTip = normY(headY + headH * 0.41f)
        val tEyes = normY(headY + headH * 0.54f)
        val tBrow = normY(headY + headH * 0.62f)
        val tCrown = 1.0f

        val hipToShoulder = (hipW / shW.coerceAtLeast(0.5f)).coerceIn(0.6f, 1.4f)
        val feminineCurve = smoothstep(0.88f, 1.14f, hipToShoulder)
        val athleticMask = 1f - 0.45f * feminineCurve
        val latFlare = 0.008f + 0.017f * muscle * athleticMask

        var vIdx = 0
        for (i in 0..stacks) {
            val s = i.toFloat() / stacks
            val y = yBottom + s * totalSpan

            val cap = when {
                s < 0.032f -> sin((s / 0.032f) * (PI.toFloat() * 0.5f)).pow(0.5f)
                s > 0.962f -> sin(((1f - s) / 0.038f) * (PI.toFloat() * 0.5f)).pow(0.55f)
                else -> 1f
            }

            val rxBase: Float
            val rzBase: Float
            var zCenter = 0f

            when {
                s < tWaist -> {
                    val u = smoothstep(0f, tWaist, s)
                    val hipRx = 0.155f * hipW
                    val waistRx = 0.113f * waW
                    rxBase = hipRx + (waistRx - hipRx) * u
                    val hipRz = 0.106f * chD
                    val waistRz = 0.084f * chD
                    rzBase = hipRz + (waistRz - hipRz) * u
                    zCenter = -0.012f * (1f - u) + 0.006f * sin(u * PI.toFloat())
                }
                s < tShoulder -> {
                    val u = smoothstep(tWaist, tShoulder, s)
                    val waistRx = 0.113f * waW
                    val chestRx = 0.184f * shW + latFlare * 0.42f
                    // Gentle shoulder-socket rounding at top of ribcage so deltoid insertion blends cleanly
                    val socketSoft = smoothstep(0.78f, 1.0f, u)
                    rxBase = waistRx + (chestRx - waistRx) * u.pow(0.84f) - socketSoft * 0.006f * shW
                    val waistRz = 0.084f * chD
                    val chestRz = 0.112f * chD
                    rzBase = waistRz + (chestRz - waistRz) * sin(u * PI.toFloat() * 0.5f)
                    zCenter = 0.009f * sin(u * PI.toFloat())
                }
                s < tNeckBase -> {
                    val u = smoothstep(tShoulder, tNeckBase, s)
                    val chestRx = 0.184f * shW + latFlare * 0.42f - 0.006f * shW
                    val neckRx = 0.053f * ((shW + headS) * 0.5f)
                    rxBase = chestRx + (neckRx - chestRx) * smoothstep(0f, 1f, u).pow(0.92f)
                    val chestRz = 0.112f * chD
                    val neckRz = 0.052f * ((chD + headS) * 0.5f)
                    rzBase = chestRz + (neckRz - chestRz) * u
                    zCenter = 0.004f * (1f - u)
                }
                s < tChin -> {
                    val u = smoothstep(tNeckBase, tChin, s)
                    val neckRx = 0.053f * ((shW + headS) * 0.5f)
                    val topNeckRx = 0.045f * headS
                    rxBase = neckRx + (topNeckRx - neckRx) * u
                    val neckRz = 0.052f * ((chD + headS) * 0.5f)
                    val topNeckRz = 0.049f * headS
                    rzBase = neckRz + (topNeckRz - neckRz) * u
                    zCenter = 0.008f * u
                }
                else -> {
                    // Loomis-proportioned Head: width ~0.68 of height, depth ~0.86 of height
                    val u = ((s - tChin) / (tCrown - tChin)).coerceIn(0f, 1f)
                    val headShape = sin(u * PI.toFloat() * 0.92f + 0.12f).pow(0.42f)
                    val jawWidth = 0.54f + 0.46f * smoothstep(0f, 0.44f, u)
                    rxBase = 0.076f * headS * headShape * jawWidth
                    rzBase = 0.095f * headS * headShape * (0.76f + 0.24f * smoothstep(0f, 0.35f, u))
                    zCenter = 0.015f - 0.013f * smoothstep(0.35f, 0.90f, u)
                }
            }

            // Skinning weights
            val (jb0, jb1, jw0, jw1) = when {
                y < spineY - 0.04f -> Quad(JointId.PELVIS, JointId.PELVIS, 1f, 0f)
                y < spineY + 0.04f -> {
                    val w = smoothstep(spineY - 0.04f, spineY + 0.04f, y)
                    Quad(JointId.PELVIS, JointId.SPINE, 1f - w, w)
                }
                y < chestY - 0.04f -> Quad(JointId.SPINE, JointId.SPINE, 1f, 0f)
                y < chestY + 0.04f -> {
                    val w = smoothstep(chestY - 0.04f, chestY + 0.04f, y)
                    Quad(JointId.SPINE, JointId.CHEST, 1f - w, w)
                }
                y < neckY - 0.03f -> Quad(JointId.CHEST, JointId.CHEST, 1f, 0f)
                y < neckY + 0.03f -> {
                    val w = smoothstep(neckY - 0.03f, neckY + 0.03f, y)
                    Quad(JointId.CHEST, JointId.NECK, 1f - w, w)
                }
                y < headY - 0.02f -> Quad(JointId.NECK, JointId.NECK, 1f, 0f)
                y < headY + 0.03f -> {
                    val w = smoothstep(headY - 0.02f, headY + 0.03f, y)
                    Quad(JointId.NECK, JointId.HEAD, 1f - w, w)
                }
                else -> Quad(JointId.HEAD, JointId.HEAD, 1f, 0f)
            }

            for (j in 0..slices) {
                val u = j.toFloat() / slices
                val theta = u * (2f * PI.toFloat())
                val cosT = cos(theta)
                val sinT = sin(theta) // +1 = front (+Z), -1 = back (-Z)
                val absC = abs(cosT)

                val rx = rxBase * cap
                val rz = rzBase * cap
                var x = cosT * rx
                var z = sinT * rz + zCenter

                if (s < tWaist) {
                    val gluteHeight = sin(smoothstep(0.02f, tWaist, s) * PI.toFloat())
                    val uPelvis = smoothstep(0f, tWaist, s)
                    if (sinT < 0f) {
                        // Gluteus maximus + gluteus medius + trochanteric lateral hollow + sacral dimples
                        val lobe = absC.pow(0.75f) * (-sinT)
                        val cleft = (1f - absC * 6.4f).coerceIn(0f, 1f) * (-sinT)
                        val gluteMed = (1f - abs(uPelvis - 0.72f) / 0.28f).coerceIn(0f, 1f) *
                            smoothstep(0.55f, 0.90f, absC) * (-sinT)
                        val sacralDimple = (1f - abs(uPelvis - 0.86f) / 0.14f).coerceIn(0f, 1f) *
                            (1f - abs(absC - 0.22f) * 6.8f).coerceIn(0f, 1f) * (-sinT)
                        // Authentic trochanteric dimple behind outer hip
                        val trochHollow = (1f - abs(uPelvis - 0.42f) / 0.22f).coerceIn(0f, 1f) *
                            (1f - abs(absC - 0.88f) * 5.0f).coerceIn(0f, 1f) * smoothstep(0.05f, 0.45f, -sinT)
                        val gluteDepth = 0.024f + 0.011f * feminineCurve + 0.010f * muscle
                        z -= gluteHeight * (lobe * gluteDepth * chD - cleft * 0.013f * chD)
                        x += cosT * gluteMed * 0.011f * muscle * hipW
                        x -= cosT * trochHollow * 0.007f * (0.4f + 0.6f * muscle) * hipW
                        z += sacralDimple * 0.0055f * muscle
                    } else {
                        // Lower rectus abdominis + inguinal V-line + iliac crest lip + navel dimple
                        val belly = (1f - absC * 1.45f).coerceIn(0f, 1f) * sinT
                        val lineaAlbaLower = (1f - absC * 8.0f).coerceIn(0f, 1f) * sinT * smoothstep(0.35f, 0.95f, uPelvis)
                        val vTargetS = 0.14f + 0.72f * absC
                        val vLineRidge = (1f - abs(uPelvis - vTargetS) / 0.14f).coerceIn(0f, 1f) *
                            smoothstep(0.18f, 0.68f, absC) * (1f - smoothstep(0.75f, 0.96f, absC)) * sinT
                        val obliqueLip = (1f - abs(uPelvis - 0.88f) / 0.16f).coerceIn(0f, 1f) *
                            smoothstep(0.62f, 0.95f, absC) * sinT
                        val navel = (1f - abs(uPelvis - 0.86f) / 0.08f).coerceIn(0f, 1f) *
                            (1f - absC * 10.5f).coerceIn(0f, 1f) * sinT
                        z += gluteHeight * belly * (0.006f + 0.0045f * muscle * athleticMask) * chD
                        z -= lineaAlbaLower * 0.005f * muscle
                        z += vLineRidge * 0.007f * muscle * athleticMask * chD
                        x += cosT * obliqueLip * 0.0085f * muscle * athleticMask
                        z -= navel * 0.0048f
                    }
                } else if (s < tNeckBase) {
                    val chestFactor = sin(smoothstep(tWaist, tShoulder, s) * PI.toFloat()).coerceIn(0f, 1f)
                    val pecCenter = tChestMid - 0.018f
                    val pecBand = (1f - abs(s - pecCenter) / 0.086f).coerceIn(0f, 1f)

                    // Smooth axillary fold / pectoral & latissimus tie-in bridging torso to shoulder socket
                    if (absC > 0.72f && s in (tShoulder - 0.070f)..(tShoulder + 0.015f)) {
                        val axU = sin(smoothstep(tShoulder - 0.070f, tShoulder + 0.015f, s) * PI.toFloat()).coerceIn(0f, 1f)
                        val axLat = smoothstep(0.72f, 0.96f, absC)
                        x += cosT * axU * axLat * 0.008f * shW
                    }

                    if (sinT > 0f) {
                        val frontSin = smoothstep(0.06f, 0.42f, sinT)

                        // 1A. Athletic / Muscular Pectoralis Major slabs (dominant when feminineCurve is low)
                        if (athleticMask > 0.02f) {
                            val lateralPec = sin(absC * PI.toFloat()).coerceIn(0f, 1f) * frontSin
                            val sternumGroove = (1f - absC * 7.6f).coerceIn(0f, 1f) * frontSin
                            val pecShape = pecBand.pow(1.18f)
                            val pecProj = (0.014f + 0.018f * muscle) * athleticMask * (1f - feminineCurve * 0.78f)
                            z += pecShape * (lateralPec * pecProj * chD - sternumGroove * (0.006f + 0.006f * muscle) * (1f - feminineCurve * 0.65f))

                            val lowerPecEdge = (1f - abs(s - (pecCenter - 0.065f)) / 0.020f).coerceIn(0f, 1f)
                            z -= lowerPecEdge * smoothstep(0.16f, 0.72f, absC) * frontSin * 0.0055f * (0.4f + 0.6f * muscle) * (1f - feminineCurve * 0.70f)
                        }

                        // 1B. Sculpted Teardrop Bust Anatomy (organic 2D radial dome, full lower pole, curved inframammary arc, open sternum)
                        if (feminineCurve > 0.02f) {
                            val sBot = pecCenter - 0.062f
                            val sTop = pecCenter + 0.056f
                            if (s in (sBot - 0.026f)..sTop) {
                                val vB = ((s - sBot) / (sTop - sBot)).coerceIn(0f, 1f)
                                val vPeak = 0.34f
                                val dyNorm = if (vB < vPeak) (vPeak - vB) / vPeak else (vB - vPeak) / (1f - vPeak)
                                val breastCenterC = 0.40f + 0.03f * (1f - shW.coerceIn(0.75f, 1.25f))
                                // Slightly wider lower pole, tapered upper tail for natural teardrop footprint
                                val widthC = 0.295f + 0.032f * (1f - smoothstep(0.20f, 0.85f, vB))
                                val dxNorm = (absC - breastCenterC) / widthC
                                val r = sqrt(dxNorm * dxNorm + dyNorm * dyNorm)

                                if (r < 1f) {
                                    val dome = cos(r * (PI.toFloat() * 0.5f)).pow(1.22f)
                                    val lowerFullness = 1f + 0.16f * (1f - smoothstep(0.15f, 0.72f, vB))
                                    val upperSoftSlope = smoothstep(0.0f, 0.24f, vB) * (0.28f + 0.72f * (1f - smoothstep(0.45f, 1.0f, vB)))
                                    val proj = (0.034f + 0.008f * (1f - muscle * 0.35f)) * feminineCurve * chD
                                    val boost = dome * lowerFullness * (0.65f + 0.35f * upperSoftSlope) * proj * frontSin
                                    z += boost * 0.96f
                                    // Gentle lateral contour outward over ribcage for graceful 3/4 silhouette
                                    x += cosT * boost * 0.24f
                                }

                                // Soft curved inframammary crease tucked around the lower rim of each breast
                                val infraSpan = (1f - abs(absC - breastCenterC) / (widthC * 0.92f)).coerceIn(0f, 1f)
                                val infraCurveS = sBot + 0.014f * (1f - infraSpan * infraSpan)
                                val infraBand = (1f - abs(s - infraCurveS) / 0.016f).coerceIn(0f, 1f)
                                z -= infraBand * infraSpan.pow(0.75f) * frontSin * 0.0052f * feminineCurve * chD

                                // Subtle upper-outer tail blending smoothly toward anterior axillary fold
                                val tailC = (1f - abs(absC - 0.66f) * 4.8f).coerceIn(0f, 1f)
                                val tailS = (1f - abs(s - (pecCenter + 0.030f)) / 0.034f).coerceIn(0f, 1f)
                                z += tailC * tailS * frontSin * 0.0055f * feminineCurve * chD
                            }
                        }

                        // Costal arch (upside-down V ribcage edge)
                        val archS = (pecCenter - 0.068f) - 0.050f * smoothstep(0.08f, 0.52f, absC)
                        val costalArch = (1f - abs(s - archS) / 0.022f).coerceIn(0f, 1f) *
                            smoothstep(0.08f, 0.50f, absC) * (1f - smoothstep(0.54f, 0.75f, absC)) * sinT
                        z += costalArch * 0.005f * (0.35f + 0.65f * muscle)

                        // Deltopectoral triangle hollow
                        val dpGroove = (1f - abs(s - (tShoulder - 0.030f)) / 0.040f).coerceIn(0f, 1f) *
                            (1f - abs(absC - 0.76f) * 5.2f).coerceIn(0f, 1f) * sinT
                        z -= dpGroove * 0.0085f * muscle

                        // 2. Clavicles (collarbones) + suprasternal notch
                        val clavS = tShoulder + (tNeckBase - tShoulder) * 0.32f
                        val clavArchS = clavS + 0.013f * smoothstep(0.12f, 0.80f, absC)
                        val clavRidge = (1f - abs(s - clavArchS) / 0.018f).coerceIn(0f, 1f) *
                            smoothstep(0.10f, 0.32f, absC) * (1f - smoothstep(0.75f, 0.96f, absC)) * sinT
                        val sternalPit = (1f - abs(s - clavS) / 0.024f).coerceIn(0f, 1f) *
                            (1f - absC * 7.0f).coerceIn(0f, 1f) * sinT
                        z += clavRidge * 0.0075f * (0.45f + 0.55f * muscle)
                        z -= sternalPit * 0.0095f * (0.5f + 0.5f * muscle)

                        // 3. Rectus Abdominis (6-pack), Linea Alba, Linea Semilunaris & Serratus Anterior
                        val abStart = tWaist - 0.015f
                        val abEnd = pecCenter - 0.064f
                        if (s in abStart..abEnd) {
                            val abU = ((s - abStart) / (abEnd - abStart).coerceAtLeast(0.01f)).coerceIn(0f, 1f)
                            val abWidthMask = (1f - absC * 2.55f).coerceIn(0f, 1f) * sinT
                            val lineaAlba = (1f - absC * 9.0f).coerceIn(0f, 1f) * sinT
                            val lineaSemilunaris = (1f - abs(absC - 0.38f) * 7.0f).coerceIn(0f, 1f) * sinT
                            val abBands = abs(sin(abU * PI.toFloat() * 3f)).pow(0.7f)
                            val abEnv = sin(abU * PI.toFloat()).coerceIn(0f, 1f)

                            z += abEnv * abWidthMask * abBands * 0.010f * muscle * athleticMask * chD
                            z -= abEnv * lineaAlba * 0.007f * muscle * athleticMask
                            z -= abEnv * lineaSemilunaris * 0.006f * muscle * athleticMask

                            val latRibMask = (1f - abs(absC - 0.78f) * 4.4f).coerceIn(0f, 1f) * smoothstep(0.05f, 0.55f, sinT)
                            val serratusWaves = abs(sin(abU * PI.toFloat() * 4f))
                            val serratusEnv = smoothstep(0.45f, 0.90f, abU)
                            x += cosT * latRibMask * serratusEnv * serratusWaves * 0.007f * muscle * athleticMask
                            z += latRibMask * serratusEnv * serratusWaves * 0.005f * muscle * athleticMask
                        }
                    } else {
                        // Back musculature: Spinal furrow, Erector Spinae, Latissimus Dorsi, Scapulae & Spine of Scapula
                        val spineGroove = (1f - absC * 7.4f).coerceIn(0f, 1f) * (-sinT)
                        val erectors = (1f - abs(absC - 0.23f) * 5.4f).coerceIn(0f, 1f) * (-sinT)
                        val erectorEnv = smoothstep(tWaist - 0.02f, tChestMid + 0.02f, s) *
                            (1f - smoothstep(tChestMid, tShoulder, s) * 0.6f)
                        z += chestFactor * spineGroove * (0.008f + 0.0065f * muscle)
                        z -= erectorEnv * erectors * 0.0095f * muscle * chD

                        val latEnv = sin(smoothstep(tWaist + 0.01f, tShoulder, s) * PI.toFloat()).coerceIn(0f, 1f)
                        val latBand = smoothstep(0.42f, 0.88f, absC) * (-sinT)
                        x += cosT * latEnv * latBand * 0.013f * muscle * athleticMask * shW
                        z -= latEnv * latBand * 0.0085f * muscle * chD

                        val scapEnv = (1f - abs(s - (tChestMid + 0.045f)) / 0.075f).coerceIn(0f, 1f)
                        val scapPlane = (1f - abs(absC - 0.48f) * 4.2f).coerceIn(0f, 1f) * (-sinT)
                        z -= scapEnv * scapPlane * 0.0095f * (0.4f + 0.6f * muscle) * chD

                        // Scapular spine ridge running diagonally toward acromion
                        val scapSpineS = (tChestMid + 0.055f) + 0.022f * smoothstep(0.28f, 0.72f, absC)
                        val scapSpine = (1f - abs(s - scapSpineS) / 0.018f).coerceIn(0f, 1f) *
                            smoothstep(0.26f, 0.72f, absC) * (-sinT)
                        z -= scapSpine * 0.006f * (0.4f + 0.6f * muscle)

                        if (s >= tShoulder) {
                            val trapU = smoothstep(tShoulder, tNeckBase, s)
                            val trapRidge = (1f - abs(absC - 0.42f) * 2.8f).coerceIn(0f, 1f) * (-sinT)
                            z -= (1f - trapU) * trapRidge * 0.011f * muscle * chD
                        }
                    }
                } else if (s < tChin) {
                    // Neck musculature: Sternocleidomastoid V-cords, Adam's apple hint, nuchal groove
                    val uNeck = smoothstep(tNeckBase, tChin, s)
                    if (sinT > 0f) {
                        val ecmTargetC = 0.10f + 0.56f * uNeck
                        val ecmCord = (1f - abs(absC - ecmTargetC) * 5.6f).coerceIn(0f, 1f) * sinT
                        val throatHollow = (1f - absC * 6.5f).coerceIn(0f, 1f) * (1f - uNeck) * sinT
                        val adamsApple = (1f - abs(uNeck - 0.52f) / 0.22f).coerceIn(0f, 1f) *
                            (1f - absC * 6.5f).coerceIn(0f, 1f) * sinT
                        z += ecmCord * 0.006f * (0.45f + 0.55f * muscle) * headS
                        x += cosT * ecmCord * 0.0038f * (0.45f + 0.55f * muscle) * headS
                        z -= throatHollow * 0.0045f * headS
                        z += adamsApple * 0.0045f * athleticMask * (0.3f + 0.7f * muscle) * headS
                    } else {
                        val nuchalGroove = (1f - absC * 5.8f).coerceIn(0f, 1f) * (-sinT)
                        val trapCols = (1f - abs(absC - 0.34f) * 4.6f).coerceIn(0f, 1f) * (-sinT)
                        z += nuchalGroove * 0.004f * muscle * headS
                        z -= trapCols * 0.005f * muscle * headS
                    }
                } else {
                    // Detailed Sculptural Head & Loomis Planes on +Z / Sides / Occiput
                    val uHead = ((s - tChin) / (tCrown - tChin)).coerceIn(0f, 1f)
                    // Flatten lateral temple planes slightly (Loomis head side-cut!)
                    if (absC > 0.74f && uHead in 0.28f..0.84f) {
                        val templeEnv = sin(((uHead - 0.28f) / 0.56f) * PI.toFloat()).coerceIn(0f, 1f)
                        val sideFlat = smoothstep(0.74f, 0.96f, absC)
                        x -= cosT * templeEnv * sideFlat * 0.0075f * headS
                    }

                    if (sinT > 0f) {
                        val frontMask = smoothstep(0.10f, 0.55f, sinT)
                        val centerStrip = (1f - absC * 5.8f).coerceIn(0f, 1f)

                        // Chin prominence + mentolabial crease
                        val chinBand = (1f - abs(s - (tChin + 0.022f)) / 0.026f).coerceIn(0f, 1f)
                        val mentoCrease = (1f - abs(s - (tChin + 0.045f)) / 0.014f).coerceIn(0f, 1f)
                        z += frontMask * chinBand * (1f - absC * 2.5f).coerceIn(0f, 1f) * 0.021f * headS
                        z -= frontMask * mentoCrease * (1f - absC * 2.8f).coerceIn(0f, 1f) * 0.006f * headS

                        // Upper & lower lips + subtle mouth parting groove + philtrum
                        val upperLip = (1f - abs(s - (tMouth + 0.009f)) / 0.012f).coerceIn(0f, 1f)
                        val lowerLip = (1f - abs(s - (tMouth - 0.009f)) / 0.012f).coerceIn(0f, 1f)
                        val mouthPart = (1f - abs(s - tMouth) / 0.005f).coerceIn(0f, 1f)
                        val lipWidth = (1f - absC * 3.4f).coerceIn(0f, 1f)
                        z += frontMask * (upperLip + lowerLip * 1.15f) * lipWidth * 0.012f * headS
                        z -= frontMask * mouthPart * lipWidth * 0.0045f * headS

                        val philtrum = (1f - abs(s - (tMouth + 0.022f)) / 0.014f).coerceIn(0f, 1f) *
                            (1f - absC * 8.0f).coerceIn(0f, 1f)
                        z -= frontMask * philtrum * 0.0035f * headS

                        // Nose bridge + tip bulb + nostril wings (alae)
                        val noseSpan = smoothstep(tNoseBase, tNoseTip, s) *
                            (1f - smoothstep(tNoseTip, tBrow, s) * 0.64f)
                        val noseTipBulb = (1f - abs(s - tNoseTip) / 0.018f).coerceIn(0f, 1f) *
                            (1f - absC * 5.0f).coerceIn(0f, 1f)
                        val nostrilWings = (1f - abs(s - (tNoseTip - 0.010f)) / 0.016f).coerceIn(0f, 1f) *
                            (1f - abs(absC - 0.16f) * 8.5f).coerceIn(0f, 1f)
                        z += frontMask * centerStrip * noseSpan * 0.024f * headS
                        z += frontMask * noseTipBulb * 0.006f * headS
                        z += frontMask * nostrilWings * 0.008f * headS

                        // Eye sockets + subtle eyelid spheres inside sockets
                        val eyeBand = (1f - abs(s - tEyes) / 0.025f).coerceIn(0f, 1f)
                        val eyeLateral = (1f - abs(absC - 0.34f) * 5.0f).coerceIn(0f, 1f)
                        val eyeBall = (1f - abs(s - tEyes) / 0.014f).coerceIn(0f, 1f) *
                            (1f - abs(absC - 0.34f) * 7.8f).coerceIn(0f, 1f)
                        z -= frontMask * eyeBand * eyeLateral * 0.0135f * headS
                        z += frontMask * eyeBall * 0.0055f * headS

                        // Brow ridge
                        val browBand = (1f - abs(s - tBrow) / 0.019f).coerceIn(0f, 1f)
                        z += frontMask * browBand * (1f - absC * 1.35f).coerceIn(0f, 1f) * 0.009f * headS

                        // Cheekbone (zygomatic) prominence + buccal hollow underneath + jaw gonial angle
                        val cheekBand = (1f - abs(s - (tNoseTip + 0.014f)) / 0.030f).coerceIn(0f, 1f)
                        val cheekLat = (1f - abs(absC - 0.56f) * 3.6f).coerceIn(0f, 1f)
                        val buccalHollow = (1f - abs(s - tMouth) / 0.024f).coerceIn(0f, 1f) *
                            (1f - abs(absC - 0.54f) * 4.2f).coerceIn(0f, 1f)
                        val jawCorner = (1f - abs(s - (tChin + 0.035f)) / 0.024f).coerceIn(0f, 1f) *
                            (1f - abs(absC - 0.70f) * 4.5f).coerceIn(0f, 1f)
                        x += cosT * cheekBand * cheekLat * 0.0065f * headS
                        z += frontMask * cheekBand * cheekLat * 0.009f * headS
                        x -= cosT * buccalHollow * 0.0035f * headS
                        z -= frontMask * buccalHollow * 0.004f * headS
                        x += cosT * jawCorner * 0.005f * headS
                    } else {
                        val skullBack = smoothstep(tChin + 0.03f, tEyes + 0.04f, s) * (-sinT)
                        z -= skullBack * 0.011f * headS
                    }
                }

                verts[vIdx * 3] = x
                verts[vIdx * 3 + 1] = y
                verts[vIdx * 3 + 2] = z
                b0[vIdx] = jb0.ordinal
                b1[vIdx] = jb1.ordinal
                w0[vIdx] = jw0
                w1[vIdx] = jw1
                vIdx++
            }
        }

        val indices = buildGridIndices(slices, stacks, outwardPositive = false)
        return SkinnedMeshTemplate("torso_and_head", JointId.CHEST, verts, indices, b0, b1, w0, w1)
    }

    /**
     * Sculpted human ear with outer helix rim, inner concha depression, and earlobe,
     * tilted naturally against the side of the skull.
     */
    private fun buildEar(
        isLeft: Boolean,
        bindPos: Array<FloatArray>,
        headS: Float,
        headH: Float
    ): SkinnedMeshTemplate {
        val side = if (isLeft) 1f else -1f
        val headPos = bindPos[JointId.HEAD.ordinal]
        val cx = headPos[0] + side * 0.075f * headS
        val cy = headPos[1] + headH * 0.44f
        val cz = headPos[2] - 0.008f * headS

        val slices = 16
        val stacks = 12
        val rx = 0.010f * headS
        val ry = 0.028f * headS
        val rz = 0.017f * headS

        val vCount = (slices + 1) * (stacks + 1)
        val verts = FloatArray(vCount * 3)
        var idx = 0
        for (i in 0..stacks) {
            val v = i.toFloat() / stacks
            val phi = v * PI.toFloat()
            val sinPhi = sin(phi)
            val cosPhi = cos(phi)
            // Taper bottom into narrow earlobe
            val lobeTaper = if (cosPhi < -0.35f) 1f + (cosPhi + 0.35f) * 0.45f else 1f

            for (j in 0..slices) {
                val u = j.toFloat() / slices
                val theta = u * (2f * PI.toFloat())
                val sinTheta = sin(theta)
                val cosTheta = cos(theta)

                var lx = sinPhi * cosTheta * rx
                val ly = cosPhi * ry
                var lz = sinPhi * sinTheta * rz * lobeTaper

                // Sculpt concha bowl hollow on outer lateral surface and helix rim edge
                val isOuter = cosTheta * side > 0.1f
                if (isOuter && sinPhi > 0.35f) {
                    val radial = sqrt(ly * ly / (ry * ry) + lz * lz / (rz * rz)).coerceIn(0f, 1.2f)
                    if (radial < 0.72f) {
                        lx -= side * (0.72f - radial) * 0.007f * headS
                    } else if (radial in 0.72f..0.98f) {
                        lx += side * 0.0025f * headS
                    }
                }

                // Slight natural flare (~15 deg around Y) and backward tilt (~10 deg around X)
                val yawTilt = -side * 0.24f
                val rx1 = lx * cos(yawTilt) + lz * sin(yawTilt)
                val rz1 = -lx * sin(yawTilt) + lz * cos(yawTilt)
                val pitchTilt = -0.16f
                val ry2 = ly * cos(pitchTilt) - rz1 * sin(pitchTilt)
                val rz2 = ly * sin(pitchTilt) + rz1 * cos(pitchTilt)

                verts[idx++] = rx1 + cx
                verts[idx++] = ry2 + cy
                verts[idx++] = rz2 + cz
            }
        }

        val inds = ArrayList<Short>(slices * stacks * 6)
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

        val b0 = IntArray(vCount) { JointId.HEAD.ordinal }
        val b1 = IntArray(vCount) { JointId.HEAD.ordinal }
        val w0 = FloatArray(vCount) { 1f }
        val w1 = FloatArray(vCount) { 0f }
        return SkinnedMeshTemplate(
            if (isLeft) "left_ear" else "right_ear",
            JointId.HEAD,
            verts,
            inds.toShortArray(),
            b0,
            b1,
            w0,
            w1
        )
    }

    /**
     * Continuous sculpted arm with 3-head deltoid, biceps/triceps/brachialis separation,
     * elbow olecranon, brachioradialis ridge, sculpted palm pads, and 4 individual curved fingers.
     */
    private fun buildArm(
        isLeft: Boolean,
        bindPos: Array<FloatArray>,
        armL: Float,
        armT: Float,
        shW: Float,
        muscle: Float
    ): SkinnedMeshTemplate {
        val side = if (isLeft) 1f else -1f
        val tag = if (isLeft) "left" else "right"
        val shJoint = if (isLeft) JointId.L_SHOULDER else JointId.R_SHOULDER
        val elJoint = if (isLeft) JointId.L_ELBOW else JointId.R_ELBOW
        val wrJoint = if (isLeft) JointId.L_WRIST else JointId.R_WRIST

        val shPos = bindPos[shJoint.ordinal]
        val elPos = bindPos[elJoint.ordinal]
        val wrPos = bindPos[wrJoint.ordinal]

        val handLen = 0.165f * armL
        val palmLen = handLen * 0.54f
        val yTop = shPos[1] + 0.056f * ((armT + shW) * 0.5f)
        val yPalmEnd = wrPos[1] - palmLen
        val totalLen = yTop - yPalmEnd

        val slices = 32
        val stacks = 50
        val mainVCount = (slices + 1) * (stacks + 1)
        val mainVerts = FloatArray(mainVCount * 3)
        val mainB0 = IntArray(mainVCount)
        val mainB1 = IntArray(mainVCount)
        val mainW0 = FloatArray(mainVCount)
        val mainW1 = FloatArray(mainVCount)

        val shBlendBottom = shPos[1] - 0.068f

        var vIdx = 0
        for (i in 0..stacks) {
            val s = i.toFloat() / stacks
            val y = yTop - s * totalLen

            val cap = when {
                s < 0.045f -> sin((s / 0.045f) * (PI.toFloat() * 0.5f)).pow(0.45f)
                s > 0.94f -> sin(((1f - s) / 0.06f) * (PI.toFloat() * 0.5f)).pow(0.48f)
                else -> 1f
            }

            // Smooth medial anchor gliding seamlessly into shoulder glenoid/ribcage socket
            val socketBlend = smoothstep(shPos[1] - 0.068f, yTop, y)
            val centerX = shPos[0] - side * socketBlend * 0.046f * shW
            val centerZ = shPos[2] + smoothstep(wrPos[1] + 0.036f, wrPos[1] - 0.020f, y) * 0.002f

            val rx: Float
            val rz: Float

            when {
                y > shPos[1] - 0.092f -> {
                    val u = smoothstep(yTop, shPos[1] - 0.092f, y)
                    val deltSwell = sin(u.pow(0.80f) * PI.toFloat())
                    val socketTaper = 1f - 0.22f * socketBlend
                    rx = (0.044f + (0.015f + 0.009f * muscle) * deltSwell) * socketTaper * armT
                    rz = (0.047f + (0.015f + 0.009f * muscle) * deltSwell) * socketTaper * armT
                }
                y > elPos[1] -> {
                    val u = ((shPos[1] - y) / (shPos[1] - elPos[1])).coerceIn(0f, 1f)
                    val muscleCurve = 1f + (0.12f + 0.12f * muscle) * sin(u * PI.toFloat())
                    // Smooth transition into elbow condyles at u=1
                    val elbowCondyle = 1f + 0.045f * smoothstep(0.82f, 1.0f, u)
                    rx = (0.048f - 0.012f * u) * muscleCurve * elbowCondyle * armT
                    rz = (0.050f - 0.012f * u) * muscleCurve * armT
                }
                y > wrPos[1] - 0.018f -> {
                    val u = ((elPos[1] - y) / (elPos[1] - wrPos[1])).coerceIn(0f, 1f)
                    val foreMuscle = 1f + (0.14f + 0.12f * muscle) * sin(u.pow(0.62f) * PI.toFloat())
                    val wristU = smoothstep(wrPos[1] + 0.024f, wrPos[1] - 0.018f, y)
                    val foreRx = (0.038f - 0.017f * u) * foreMuscle * armT
                    val foreRz = (0.040f - 0.010f * u) * foreMuscle * armT
                    val palmStartRx = 0.0175f * armT
                    val palmStartRz = 0.0285f * armT
                    rx = foreRx + (palmStartRx - foreRx) * wristU
                    rz = foreRz + (palmStartRz - foreRz) * wristU
                }
                else -> {
                    // Sculpted Metacarpal Palm widening cleanly to the knuckle ridge
                    val u = ((wrPos[1] - y) / palmLen).coerceIn(0f, 1f)
                    rx = (0.0175f - 0.0025f * u) * armT
                    rz = (0.0285f + 0.0145f * smoothstep(0.08f, 0.88f, u)) * armT
                }
            }

            // C1-continuous base bone weights; shoulder/elbow/wrist smoothly overlap with zero step jumps
            val baseShBlend = if (y > shBlendBottom) smoothstep(yTop, shBlendBottom, y) else 1f
            val (jb0, jb1, jw0, jw1) = when {
                y > shBlendBottom -> Quad(JointId.CHEST, shJoint, 1f - baseShBlend, baseShBlend)
                y > elPos[1] + 0.052f -> Quad(shJoint, shJoint, 1f, 0f)
                y > elPos[1] - 0.052f -> {
                    val w = smoothstep(elPos[1] + 0.052f, elPos[1] - 0.052f, y)
                    Quad(shJoint, elJoint, 1f - w, w)
                }
                y > wrPos[1] + 0.032f -> Quad(elJoint, elJoint, 1f, 0f)
                y > wrPos[1] - 0.022f -> {
                    val w = smoothstep(wrPos[1] + 0.032f, wrPos[1] - 0.022f, y)
                    Quad(elJoint, wrJoint, 1f - w, w)
                }
                else -> Quad(wrJoint, wrJoint, 1f, 0f)
            }

            for (j in 0..slices) {
                val theta = (j.toFloat() / slices) * (2f * PI.toFloat())
                val cosT = cos(theta)
                val sinT = sin(theta)
                val outSide = cosT * side // +1 outer/dorsal side, -1 inner/palmar side

                var radialMod = 1f
                var dz = 0f
                var dx = 0f
                var dy = 0f

                when {
                    y > shPos[1] - 0.092f -> {
                        val uDelt = smoothstep(yTop, shPos[1] - 0.092f, y)
                        val deltEnv = sin(uDelt * PI.toFloat()).coerceIn(0f, 1f)
                        val threeHeads = cos((theta - (if (isLeft) 0f else PI.toFloat())) * 3f)
                        radialMod += deltEnv * threeHeads * 0.065f * muscle
                        // Angle top of shoulder socket naturally down toward trapezius/axilla
                        if (socketBlend > 0.01f && outSide < 0f) {
                            dy -= socketBlend * (-outSide) * 0.018f * armT
                        }
                    }
                    y > elPos[1] -> {
                        val uArm = ((shPos[1] - y) / (shPos[1] - elPos[1])).coerceIn(0f, 1f)
                        val bicepEnv = sin(smoothstep(0.18f, 0.90f, uArm) * PI.toFloat()).coerceIn(0f, 1f)
                        val tricepEnv = sin(smoothstep(0.08f, 0.72f, uArm) * PI.toFloat()).coerceIn(0f, 1f)
                        val bicepPeak = smoothstep(0.15f, 0.85f, sinT)
                        val tricepPeak = smoothstep(0.10f, 0.85f, -sinT) * (0.75f + 0.25f * abs(cosT))
                        val latGroove = (1f - abs(sinT) * 4.5f).coerceIn(0f, 1f) * smoothstep(0.2f, 0.9f, outSide)
                        dz += (bicepEnv * bicepPeak * 0.009f - tricepEnv * tricepPeak * 0.010f) * muscle * armT
                        radialMod -= bicepEnv * latGroove * 0.085f * muscle
                    }
                    y > wrPos[1] -> {
                        val uFore = ((elPos[1] - y) / (elPos[1] - wrPos[1])).coerceIn(0f, 1f)
                        val brTargetSin = 0.1f + 0.65f * uFore
                        val brMask = (1f - abs(sinT - brTargetSin) * 2.5f).coerceIn(0f, 1f) *
                            smoothstep(-0.1f, 0.8f, outSide) *
                            sin(smoothstep(0f, 0.75f, uFore) * PI.toFloat()).coerceIn(0f, 1f)
                        radialMod += brMask * 0.115f * muscle
                        // Elbow olecranon bump at proximal back (-Z)
                        if (uFore < 0.14f && sinT < -0.45f) {
                            dz -= (1f - uFore / 0.14f) * (-sinT) * 0.006f * armT
                        }
                        // Ulnar styloid bump at distal outer wrist
                        if (uFore > 0.85f && outSide > 0.4f && sinT < 0.2f) {
                            radialMod += (uFore - 0.85f) * 0.42f * outSide
                        }
                    }
                    else -> {
                        // Sculpted palm heel (thenar +Z, hypothenar -Z) & knuckle bumps on dorsal (+outSide)
                        val uPalm = ((wrPos[1] - y) / palmLen).coerceIn(0f, 1f)
                        if (outSide < -0.2f) {
                            val padEnv = sin(uPalm * PI.toFloat()).coerceIn(0f, 1f)
                            val thenar = smoothstep(0.15f, 0.85f, sinT) * (1f - uPalm * 0.35f)
                            val hypo = smoothstep(0.15f, 0.85f, -sinT)
                            dx -= side * padEnv * (thenar * 0.0065f + hypo * 0.0045f) * armT
                        }
                        if (uPalm > 0.76f && outSide > 0.08f) {
                            val knuckEnv = smoothstep(0.76f, 0.96f, uPalm) * outSide
                            val fourKnuckles = abs(cos(sinT * PI.toFloat() * 2.0f)).pow(1.4f)
                            dx += side * knuckEnv * fourKnuckles * 0.0034f * armT
                        }
                    }
                }

                // Directional smooth shoulder weight: lateral deltoid follows arm earlier, armpit stays anchored to ribcage longer
                var effW0 = jw0
                var effW1 = jw1
                if (y > shBlendBottom) {
                    val armW = baseShBlend.pow(1f - 0.22f * outSide)
                    effW0 = 1f - armW
                    effW1 = armW
                }

                mainVerts[vIdx * 3] = centerX + cosT * rx * cap * radialMod + dx
                mainVerts[vIdx * 3 + 1] = y + dy
                mainVerts[vIdx * 3 + 2] = centerZ + sinT * rz * cap * radialMod + dz
                mainB0[vIdx] = jb0.ordinal
                mainB1[vIdx] = jb1.ordinal
                mainW0[vIdx] = effW0
                mainW1[vIdx] = effW1
                vIdx++
            }
        }
        val mainIndices = buildGridIndices(slices, stacks, outwardPositive = true)

        // Append 4 individual sculpted curved fingers (Index, Middle, Ring, Little) skinned to wrJoint
        data class FingerSpec(val zOffset: Float, val length: Float, val radius: Float, val curlX: Float, val splayZ: Float)
        val fingerSpecs = listOf(
            FingerSpec(zOffset = +0.025f * armT, length = 0.078f * armL, radius = 0.0086f * armT, curlX = 0.014f * armL, splayZ = +0.005f * armT),
            FingerSpec(zOffset = +0.008f * armT, length = 0.086f * armL, radius = 0.0089f * armT, curlX = 0.018f * armL, splayZ = +0.001f * armT),
            FingerSpec(zOffset = -0.010f * armT, length = 0.079f * armL, radius = 0.0084f * armT, curlX = 0.021f * armL, splayZ = -0.003f * armT),
            FingerSpec(zOffset = -0.026f * armT, length = 0.064f * armL, radius = 0.0073f * armT, curlX = 0.023f * armL, splayZ = -0.007f * armT)
        )

        val allVerts = ArrayList<Float>(mainVerts.size + 4 * 13 * 11 * 3)
        mainVerts.forEach { allVerts.add(it) }
        val allB0 = mainB0.toMutableList()
        val allB1 = mainB1.toMutableList()
        val allW0 = mainW0.toMutableList()
        val allW1 = mainW1.toMutableList()
        val allInds = mainIndices.toMutableList()

        val fSlices = 10
        val fStacks = 10
        val fStride = fSlices + 1

        for (spec in fingerSpecs) {
            val baseVertIdx = allVerts.size / 3
            val startY = yPalmEnd + 0.013f * armL
            val startZ = wrPos[2] + 0.002f + spec.zOffset
            val startX = wrPos[0] - side * 0.001f * armT

            for (fi in 0..fStacks) {
                val ft = fi.toFloat() / fStacks
                val fCap = when {
                    ft < 0.07f -> sin((ft / 0.07f) * (PI.toFloat() * 0.5f)).pow(0.45f)
                    ft > 0.90f -> sin(((1f - ft) / 0.10f) * (PI.toFloat() * 0.5f)).pow(0.45f)
                    else -> 1f
                }
                // Flared proximal web base so fingers emerge seamlessly from metacarpals
                val baseWebFlare = 1f + 0.16f * (1f - smoothstep(0.0f, 0.22f, ft))
                val knuckleWave = 1f + 0.08f * sin(ft * PI.toFloat() * 3f).pow(2f)
                val fR = spec.radius * (1f - 0.30f * ft) * knuckleWave * baseWebFlare * fCap
                val fy = startY - ft * spec.length
                val fx = startX - side * (ft * ft * spec.curlX)
                val fz = startZ + ft * spec.splayZ

                for (fj in 0..fSlices) {
                    val theta = (fj.toFloat() / fSlices) * (2f * PI.toFloat())
                    allVerts.add(fx + cos(theta) * fR * 0.92f)
                    allVerts.add(fy)
                    allVerts.add(fz + sin(theta) * fR)
                    allB0.add(wrJoint.ordinal)
                    allB1.add(wrJoint.ordinal)
                    allW0.add(1f)
                    allW1.add(0f)
                }
            }

            for (fi in 0 until fStacks) {
                for (fj in 0 until fSlices) {
                    val a = (baseVertIdx + fi * fStride + fj).toShort()
                    val b = (baseVertIdx + (fi + 1) * fStride + fj).toShort()
                    val c = (baseVertIdx + (fi + 1) * fStride + (fj + 1)).toShort()
                    val d = (baseVertIdx + fi * fStride + (fj + 1)).toShort()
                    allInds.add(a); allInds.add(d); allInds.add(b)
                    allInds.add(b); allInds.add(d); allInds.add(c)
                }
            }
        }

        return SkinnedMeshTemplate(
            groupName = "${tag}_arm",
            primaryJoint = shJoint,
            bindVertices = allVerts.toFloatArray(),
            indices = allInds.toShortArray(),
            bone0 = allB0.toIntArray(),
            bone1 = allB1.toIntArray(),
            weight0 = allW0.toFloatArray(),
            weight1 = allW1.toFloatArray()
        )
    }

    /**
     * Sculpted curved thumb anchored seamlessly into the thenar pad of the palm.
     */
    private fun buildThumb(
        isLeft: Boolean,
        bindPos: Array<FloatArray>,
        armL: Float,
        armT: Float
    ): SkinnedMeshTemplate {
        val side = if (isLeft) 1f else -1f
        val wrJoint = if (isLeft) JointId.L_WRIST else JointId.R_WRIST
        val wrPos = bindPos[wrJoint.ordinal]

        val slices = 14
        val stacks = 12
        val vCount = (slices + 1) * (stacks + 1)
        val verts = FloatArray(vCount * 3)

        val thumbLen = 0.072f * armL
        val startX = wrPos[0] - side * 0.008f * armT
        val startY = wrPos[1] - 0.018f * armL
        val startZ = wrPos[2] + 0.023f * armT

        var idx = 0
        for (i in 0..stacks) {
            val t = i.toFloat() / stacks
            val cap = when {
                t < 0.08f -> sin((t / 0.08f) * (PI.toFloat() * 0.5f)).pow(0.45f)
                t > 0.88f -> sin(((1f - t) / 0.12f) * (PI.toFloat() * 0.5f)).pow(0.45f)
                else -> 1f
            }
            // Wide thenar saddle base merging cleanly into palm, tapering to sculpted tip
            val baseFlare = 1f + 0.34f * (1f - smoothstep(0f, 0.30f, t))
            val jointWave = 1f + 0.08f * sin(t * PI.toFloat() * 2f).pow(2f)
            val rx = 0.0105f * armT * (1f - 0.25f * t) * baseFlare * jointWave * cap
            val rz = 0.0115f * armT * (1f - 0.25f * t) * baseFlare * jointWave * cap

            val cx = startX - side * (0.010f * t + 0.010f * t * t) * armT
            val cy = startY - t * thumbLen
            val cz = startZ + (0.030f * t + 0.006f * sin(t * PI.toFloat())) * armL

            for (j in 0..slices) {
                val theta = (j.toFloat() / slices) * (2f * PI.toFloat())
                verts[idx++] = cx + cos(theta) * rx
                verts[idx++] = cy
                verts[idx++] = cz + sin(theta) * rz
            }
        }

        val indices = buildGridIndices(slices, stacks, outwardPositive = true)
        val b0 = IntArray(vCount) { wrJoint.ordinal }
        val b1 = IntArray(vCount) { wrJoint.ordinal }
        val w0 = FloatArray(vCount) { 1f }
        val w1 = FloatArray(vCount) { 0f }
        return SkinnedMeshTemplate(
            if (isLeft) "left_thumb" else "right_thumb",
            wrJoint,
            verts,
            indices,
            b0,
            b1,
            w0,
            w1
        )
    }

    /**
     * Continuous sculpted leg with quadriceps (rectus femoris, vastus lateralis, vastus medialis),
     * hamstrings, patella + tendon, tibial shin crest, twin gastrocnemius calf heads, Achilles tendon,
     * ankle malleoli, and anatomically arched 5-toe contoured foot.
     */
    private fun buildLeg(
        isLeft: Boolean,
        bindPos: Array<FloatArray>,
        legT: Float,
        hipW: Float,
        chD: Float,
        muscle: Float
    ): SkinnedMeshTemplate {
        val side = if (isLeft) 1f else -1f
        val tag = if (isLeft) "left" else "right"
        val hipJoint = if (isLeft) JointId.L_HIP else JointId.R_HIP
        val kneeJoint = if (isLeft) JointId.L_KNEE else JointId.R_KNEE
        val ankleJoint = if (isLeft) JointId.L_ANKLE else JointId.R_ANKLE

        val hipPos = bindPos[hipJoint.ordinal]
        val kneePos = bindPos[kneeJoint.ordinal]
        val anklePos = bindPos[ankleJoint.ordinal]

        val footH = 0.068f
        val yTop = hipPos[1] + 0.068f
        val yBottom = anklePos[1] - footH
        val totalLen = yTop - yBottom

        val slices = 36
        val stacks = 64
        val vCount = (slices + 1) * (stacks + 1)
        val verts = FloatArray(vCount * 3)
        val b0 = IntArray(vCount)
        val b1 = IntArray(vCount)
        val w0 = FloatArray(vCount)
        val w1 = FloatArray(vCount)

        val hipBlendBottom = hipPos[1] - 0.065f

        var vIdx = 0
        for (i in 0..stacks) {
            val s = i.toFloat() / stacks
            val y = yTop - s * totalLen

            val cap = when {
                s < 0.04f -> sin((s / 0.04f) * (PI.toFloat() * 0.5f)).pow(0.45f)
                s > 0.96f -> sin(((1f - s) / 0.04f) * (PI.toFloat() * 0.5f)).pow(0.45f)
                else -> 1f
            }

            val legProgress = ((hipPos[1] - y) / (hipPos[1] - anklePos[1])).coerceIn(0f, 1f)
            val hipSocketBlend = smoothstep(hipPos[1] - 0.025f, yTop, y)
            val centerX = hipPos[0] - side * (0.015f * hipW * legProgress + hipSocketBlend * 0.026f * hipW)
            var centerZ = -hipSocketBlend * 0.006f * chD

            val rx: Float
            val rz: Float

            when {
                y > kneePos[1] -> {
                    val u = ((yTop - y) / (yTop - kneePos[1])).coerceIn(0f, 1f)
                    val quadCurve = 1f + (0.10f + 0.085f * muscle) * sin(u * PI.toFloat())
                    // Smoothly tuck upper socket into pelvis & softly round femoral condyles into knee
                    val socketTaper = 1f - 0.24f * hipSocketBlend
                    val condyleFlare = 1f + 0.035f * smoothstep(0.84f, 1.0f, u)
                    rx = (0.081f - 0.028f * u) * quadCurve * socketTaper * condyleFlare * legT
                    rz = (0.083f - 0.028f * u) * quadCurve * socketTaper * legT
                    centerZ += 0.008f * sin(u * PI.toFloat())
                }
                y > anklePos[1] - 0.018f -> {
                    val u = ((kneePos[1] - y) / (kneePos[1] - anklePos[1])).coerceIn(0f, 1f)
                    val calfSwell = sin((1f - u).pow(1.4f) * PI.toFloat()).coerceAtLeast(0f)
                    val shinRx = (0.053f - 0.018f * u + (0.007f + 0.0065f * muscle) * calfSwell) * legT
                    val shinRz = (0.055f - 0.017f * u + (0.014f + 0.0095f * muscle) * calfSwell) * legT
                    val ankleBlend = smoothstep(anklePos[1] + 0.022f, anklePos[1] - 0.018f, y)
                    val uFootStart = ((anklePos[1] - y) / footH).coerceIn(0f, 1f)
                    val footRx = (0.036f + 0.011f * smoothstep(0.18f, 0.78f, uFootStart)) * legT
                    val footRz = (0.041f + 0.073f * smoothstep(0.12f, 0.85f, uFootStart)) * legT
                    rx = shinRx + (footRx - shinRx) * ankleBlend
                    rz = shinRz + (footRz - shinRz) * ankleBlend
                    val shinZ = -(0.009f + 0.004f * muscle) * calfSwell
                    val footZ = 0.060f * smoothstep(0.08f, 0.90f, uFootStart)
                    centerZ = shinZ + (footZ - shinZ) * ankleBlend
                }
                else -> {
                    val u = ((anklePos[1] - y) / footH).coerceIn(0f, 1f)
                    rx = (0.036f + 0.011f * smoothstep(0.18f, 0.78f, u)) * legT
                    rz = (0.041f + 0.073f * smoothstep(0.12f, 0.85f, u)) * legT
                    centerZ = 0.060f * smoothstep(0.08f, 0.90f, u)
                }
            }

            // C1-continuous bone weights across pelvis/hip, knee, and ankle with zero step discontinuities
            val baseHipBlend = if (y > hipBlendBottom) smoothstep(yTop, hipBlendBottom, y) else 1f
            val (jb0, jb1, jw0, jw1) = when {
                y > hipBlendBottom -> Quad(JointId.PELVIS, hipJoint, 1f - baseHipBlend, baseHipBlend)
                y > kneePos[1] + 0.056f -> Quad(hipJoint, hipJoint, 1f, 0f)
                y > kneePos[1] - 0.056f -> {
                    val w = smoothstep(kneePos[1] + 0.056f, kneePos[1] - 0.056f, y)
                    Quad(hipJoint, kneeJoint, 1f - w, w)
                }
                y > anklePos[1] + 0.034f -> Quad(kneeJoint, kneeJoint, 1f, 0f)
                y > anklePos[1] - 0.024f -> {
                    val w = smoothstep(anklePos[1] + 0.034f, anklePos[1] - 0.024f, y)
                    Quad(kneeJoint, ankleJoint, 1f - w, w)
                }
                else -> Quad(ankleJoint, ankleJoint, 1f, 0f)
            }

            for (j in 0..slices) {
                val theta = (j.toFloat() / slices) * (2f * PI.toFloat())
                val cosT = cos(theta)
                val sinT = sin(theta)
                val outSide = cosT * side // +1 outer/lateral side of leg, -1 inner/medial

                var x = centerX + cosT * rx * cap
                var yOut = y
                var z = centerZ + sinT * rz * cap

                when {
                    y > kneePos[1] -> {
                        val uThigh = ((yTop - y) / (yTop - kneePos[1])).coerceIn(0f, 1f)
                        val rfEnv = sin(smoothstep(0.18f, 0.88f, uThigh) * PI.toFloat()).coerceIn(0f, 1f)
                        val rfStrip = (1f - abs(cosT) * 2.4f).coerceIn(0f, 1f) * smoothstep(0.25f, 0.9f, sinT)
                        z += rfEnv * rfStrip * 0.009f * muscle * legT

                        val vlEnv = sin(smoothstep(0.22f, 0.85f, uThigh) * PI.toFloat()).coerceIn(0f, 1f)
                        val vlLobe = smoothstep(0.25f, 0.85f, outSide) * smoothstep(-0.25f, 0.65f, sinT)
                        x += side * vlEnv * vlLobe * 0.0095f * muscle * legT
                        val itGroove = (1f - abs(sinT + 0.12f) * 5.0f).coerceIn(0f, 1f) * smoothstep(0.55f, 0.98f, outSide)
                        x -= side * vlEnv * itGroove * 0.0055f * muscle * legT

                        val vmEnv = (1f - abs(uThigh - 0.80f) / 0.18f).coerceIn(0f, 1f)
                        val vmLobe = smoothstep(0.15f, 0.80f, -outSide) * smoothstep(0.10f, 0.85f, sinT)
                        x -= side * vmEnv * vmLobe * 0.008f * muscle * legT
                        z += vmEnv * vmLobe * 0.008f * muscle * legT

                        val hamEnv = sin(smoothstep(0.20f, 0.88f, uThigh) * PI.toFloat()).coerceIn(0f, 1f)
                        val hamSplit = (1f - abs(cosT) * 5.5f).coerceIn(0f, 1f) * smoothstep(0.35f, 0.9f, -sinT)
                        z += hamEnv * hamSplit * 0.005f * muscle * legT
                    }
                    y > anklePos[1] -> {
                        val uShin = ((kneePos[1] - y) / (kneePos[1] - anklePos[1])).coerceIn(0f, 1f)
                        val shinEnv = sin(smoothstep(0.08f, 0.82f, uShin) * PI.toFloat()).coerceIn(0f, 1f)
                        val tibialCrest = (1f - abs(outSide + 0.10f) * 5.0f).coerceIn(0f, 1f) * smoothstep(0.5f, 0.98f, sinT)
                        val tibAnterior = (1f - abs(outSide - 0.45f) * 3.2f).coerceIn(0f, 1f) * smoothstep(0.2f, 0.85f, sinT)
                        z += shinEnv * (tibialCrest * 0.0048f + tibAnterior * 0.007f * muscle) * legT

                        if (sinT < -0.15f) {
                            val medCalf = (1f - abs(uShin - 0.34f) / 0.24f).coerceIn(0f, 1f) *
                                smoothstep(0.08f, 0.72f, -outSide) * (-sinT)
                            val latCalf = (1f - abs(uShin - 0.27f) / 0.22f).coerceIn(0f, 1f) *
                                smoothstep(0.08f, 0.72f, outSide) * (-sinT)
                            val calfCleft = (1f - abs(cosT) * 6.5f).coerceIn(0f, 1f) *
                                (1f - abs(uShin - 0.30f) / 0.22f).coerceIn(0f, 1f) * (-sinT)
                            z -= (medCalf * 0.0115f + latCalf * 0.0095f - calfCleft * 0.007f) * muscle * legT
                            x -= side * medCalf * 0.006f * muscle * legT
                            x += side * latCalf * 0.005f * muscle * legT

                            if (uShin > 0.62f) {
                                val achEnv = smoothstep(0.62f, 0.92f, uShin)
                                val achGrooves = (1f - abs(abs(cosT) - 0.35f) * 4.5f).coerceIn(0f, 1f) * (-sinT)
                                z += achEnv * achGrooves * 0.007f * (0.4f + 0.6f * muscle) * legT
                            }
                        }

                        if (uShin > 0.90f) {
                            val malEnv = smoothstep(0.90f, 1.0f, uShin) * smoothstep(0.45f, 0.95f, abs(cosT))
                            x += cosT * malEnv * 0.006f * legT
                        }
                    }
                    else -> {
                        // Sculpted Foot: narrow calcaneus heel, medial arch, dorsal extensor slope, asymmetric 5-toe curve
                        val uFoot = ((anklePos[1] - y) / footH).coerceIn(0f, 1f)
                        if (sinT < -0.2f) {
                            // Narrow heel pad
                            x -= cosT * smoothstep(-0.2f, -0.9f, sinT) * 0.010f * legT
                        }
                        if (uFoot > 0.55f && sinT > 0.2f) {
                            // Asymmetric forefoot: big toe medial (-outSide) longer, lateral pinky toe shorter
                            val toeSweep = (-outSide) * 0.018f * smoothstep(0.45f, 0.95f, sinT)
                            // Subtle 5-toe ripple at front tip
                            val toeRidges = if (uFoot > 0.72f && sinT > 0.65f) {
                                0.0032f * abs(sin(outSide * PI.toFloat() * 2.5f)) * smoothstep(0.72f, 0.95f, uFoot)
                            } else 0f
                            z += toeSweep + toeRidges
                        }
                        // Medial arch lift along bottom-inner midfoot
                        if (uFoot > 0.78f && outSide < -0.15f && sinT in -0.2f..0.45f) {
                            val archMask = smoothstep(-0.15f, -0.85f, outSide) *
                                (1f - abs(sinT - 0.12f) * 2.5f).coerceIn(0f, 1f)
                            yOut += archMask * 0.008f * smoothstep(0.78f, 0.98f, uFoot)
                        }
                    }
                }

                // Patella kneecap + patellar tendon + popliteal back hollow
                val kneeDist = abs(y - kneePos[1])
                if (kneeDist < 0.055f) {
                    if (sinT > 0.3f) {
                        val patella = (1f - kneeDist / 0.045f).coerceIn(0f, 1f) * smoothstep(0.3f, 0.9f, sinT)
                        z += patella * 0.0105f * legT
                        if (y < kneePos[1] - 0.015f) {
                            val tendonMask = (1f - abs(cosT) * 4.5f).coerceIn(0f, 1f) * smoothstep(0.4f, 0.95f, sinT)
                            z += tendonMask * 0.0045f * legT
                        }
                    } else if (sinT < -0.35f) {
                        // Subtle popliteal fossa crease behind knee
                        val popHollow = (1f - kneeDist / 0.038f).coerceIn(0f, 1f) * smoothstep(0.35f, 0.95f, -sinT)
                        z += popHollow * 0.0045f * legT
                    }
                }

                // Natural downward inguinal angle on medial top of hip socket
                if (hipSocketBlend > 0.01f && outSide < -0.15f) {
                    yOut -= hipSocketBlend * (-outSide) * 0.014f
                }

                // Directional smooth hip weight: front thigh follows hip joint earlier, gluteal fold stays anchored longer
                var effW0 = jw0
                var effW1 = jw1
                if (y > hipBlendBottom) {
                    val thighW = baseHipBlend.pow(1f - 0.20f * sinT)
                    effW0 = 1f - thighW
                    effW1 = thighW
                }

                verts[vIdx * 3] = x
                verts[vIdx * 3 + 1] = yOut
                verts[vIdx * 3 + 2] = z
                b0[vIdx] = jb0.ordinal
                b1[vIdx] = jb1.ordinal
                w0[vIdx] = effW0
                w1[vIdx] = effW1
                vIdx++
            }
        }

        val indices = buildGridIndices(slices, stacks, outwardPositive = true)
        return SkinnedMeshTemplate("${tag}_leg", hipJoint, verts, indices, b0, b1, w0, w1)
    }

    private fun buildGridIndices(slices: Int, stacks: Int, outwardPositive: Boolean): ShortArray {
        val inds = ShortArray(slices * stacks * 6)
        val stride = slices + 1
        var idx = 0
        for (i in 0 until stacks) {
            for (j in 0 until slices) {
                val a = (i * stride + j).toShort()
                val b = ((i + 1) * stride + j).toShort()
                val c = ((i + 1) * stride + (j + 1)).toShort()
                val d = (i * stride + (j + 1)).toShort()
                if (outwardPositive) {
                    inds[idx++] = a; inds[idx++] = d; inds[idx++] = b
                    inds[idx++] = b; inds[idx++] = d; inds[idx++] = c
                } else {
                    inds[idx++] = a; inds[idx++] = b; inds[idx++] = d
                    inds[idx++] = b; inds[idx++] = c; inds[idx++] = d
                }
            }
        }
        return inds
    }

    private data class Quad(val a: JointId, val b: JointId, val wa: Float, val wb: Float)
}

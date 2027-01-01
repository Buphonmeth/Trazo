package android.opengl

import kotlin.math.cos
import kotlin.math.sin
import kotlin.math.sqrt

/** Stub mínimo de android.opengl.Matrix para ejecutar el builder en JVM. */
object Matrix {
    fun setIdentityM(sm: FloatArray, so: Int) {
        for (i in 0 until 16) sm[so + i] = 0f
        sm[so] = 1f; sm[so + 5] = 1f; sm[so + 10] = 1f; sm[so + 15] = 1f
    }

    fun translateM(m: FloatArray, mo: Int, x: Float, y: Float, z: Float) {
        m[mo + 12] = m[mo + 12] + m[mo] * x + m[mo + 4] * y + m[mo + 8] * z
        m[mo + 13] = m[mo + 13] + m[mo + 1] * x + m[mo + 5] * y + m[mo + 9] * z
        m[mo + 14] = m[mo + 14] + m[mo + 2] * x + m[mo + 6] * y + m[mo + 10] * z
        m[mo + 15] = m[mo + 15] + m[mo + 3] * x + m[mo + 7] * y + m[mo + 11] * z
    }

    fun scaleM(m: FloatArray, mo: Int, x: Float, y: Float, z: Float) {
        for (i in 0 until 4) {
            m[mo + i] *= x; m[mo + 4 + i] *= y; m[mo + 8 + i] *= z
        }
    }

    fun rotateM(m: FloatArray, mo: Int, a: Float, x: Float, y: Float, z: Float) {
        val l = sqrt(x * x + y * y + z * z)
        if (l == 0f) return
        val nx = x / l; val ny = y / l; val nz = z / l
        val r = FloatArray(16); setIdentityM(r, 0)
        val ang = Math.toRadians(a.toDouble())
        val c = cos(ang).toFloat(); val s = sin(ang).toFloat(); val oc = 1f - c
        r[0] = c + nx * nx * oc; r[4] = nx * ny * oc - nz * s; r[8] = nx * nz * oc + ny * s
        r[1] = ny * nx * oc + nz * s; r[5] = c + ny * ny * oc; r[9] = ny * nz * oc - nx * s
        r[2] = nz * nx * oc - ny * s; r[6] = nz * ny * oc + nx * s; r[10] = c + nz * nz * oc
        val out = FloatArray(16)
        multiplyMM(out, 0, m, mo, r, 0)
        System.arraycopy(out, 0, m, mo, 16)
    }

    fun multiplyMM(dst: FloatArray, doff: Int, a: FloatArray, aoff: Int,
                   b: FloatArray, boff: Int) {
        val r = FloatArray(16)
        for (c in 0 until 4) for (row in 0 until 4) {
            var s = 0f
            for (k in 0 until 4) s += a[aoff + k * 4 + row] * b[boff + c * 4 + k]
            r[c * 4 + row] = s
        }
        System.arraycopy(r, 0, dst, doff, 16)
    }

    fun multiplyMV(dst: FloatArray, doff: Int, m: FloatArray, moff: Int,
                   v: FloatArray, voff: Int) {
        val res = FloatArray(4)
        for (row in 0 until 4) {
            var s = 0f
            for (k in 0 until 4) s += m[moff + k * 4 + row] * v[voff + k]
            res[row] = s
        }
        System.arraycopy(res, 0, dst, doff, 4)
    }

    fun invertM(dst: FloatArray, doff: Int, src: FloatArray, soff: Int): Boolean {
        val m = Array(4) { r -> DoubleArray(8) { c ->
            if (c < 4) src[soff + c * 4 + r].toDouble()
            else if (c - 4 == r) 1.0 else 0.0
        } }
        for (col in 0 until 4) {
            var piv = col
            for (r in col + 1 until 4) if (kotlin.math.abs(m[r][col]) > kotlin.math.abs(m[piv][col])) piv = r
            if (kotlin.math.abs(m[piv][col]) < 1e-12) return false
            val tmp = m[col]; m[col] = m[piv]; m[piv] = tmp
            val d = m[col][col]
            for (c in 0 until 8) m[col][c] /= d
            for (r in 0 until 4) if (r != col) {
                val f = m[r][col]
                for (c in 0 until 8) m[r][c] -= f * m[col][c]
            }
        }
        for (c in 0 until 4) for (r in 0 until 4) dst[doff + c * 4 + r] = m[r][c + 4].toFloat()
        return true
    }
}

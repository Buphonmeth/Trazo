import com.example.engine3d.ObjExporter
import com.example.model.BodyProportions
import com.example.model.PosePresets
import java.io.File

fun main(args: Array<String>) {
    val dir = File(if (args.isNotEmpty()) args[0] else "../build/personaje3d")
    dir.mkdirs()
    val variants = listOf(
        "esbelta" to BodyProportions(
            heightScale = 1.04f, headScale = 0.96f, shoulderWidth = 0.88f,
            chestDepth = 0.94f, waistWidth = 0.78f, hipWidth = 1.02f,
            armLength = 1.02f, armThickness = 0.82f, legLength = 1.06f,
            legThickness = 0.88f, muscleDefinition = 0.66f),
        "natural" to BodyProportions(
            heightScale = 1.00f, headScale = 1.00f, shoulderWidth = 1.00f,
            chestDepth = 1.00f, waistWidth = 0.94f, hipWidth = 1.02f,
            armLength = 1.00f, armThickness = 0.95f, legLength = 1.00f,
            legThickness = 0.96f, muscleDefinition = 0.72f),
        "curva" to BodyProportions(
            heightScale = 1.02f, headScale = 0.98f, shoulderWidth = 0.92f,
            chestDepth = 1.08f, waistWidth = 0.78f, hipWidth = 1.20f,
            armLength = 1.00f, armThickness = 0.90f, legLength = 1.00f,
            legThickness = 1.06f, muscleDefinition = 0.68f),
        "robusta" to BodyProportions(
            heightScale = 1.00f, headScale = 1.00f, shoulderWidth = 1.08f,
            chestDepth = 1.10f, waistWidth = 1.02f, hipWidth = 1.08f,
            armLength = 1.00f, armThickness = 1.10f, legLength = 1.00f,
            legThickness = 1.12f, muscleDefinition = 0.95f)
    )
    val aPose = PosePresets.all.first { it.id == "a_pose" }
    val walk = PosePresets.all.first { it.id == "walking" }
    for ((name, p) in variants) {
        val f = File(dir, "personaje_$name.obj")
        f.writeText(ObjExporter.generateObj("ATS " + name, p, aPose.rotations))
        println("OBJ ${f.absolutePath} ${f.length()}")
    }
    val fw = File(dir, "personaje_walking.obj")
    fw.writeText(ObjExporter.generateObj("ATS walking", variants[1].second, walk.rotations))
    println("OBJ ${fw.absolutePath} ${fw.length()}")
}

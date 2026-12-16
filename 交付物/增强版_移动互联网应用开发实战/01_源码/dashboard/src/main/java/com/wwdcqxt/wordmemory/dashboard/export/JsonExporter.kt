package com.wwdcqxt.wordmemory.dashboard.export

import android.content.ContentValues
import android.content.Context
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import com.wwdcqxt.wordmemory.dashboard.data.DashboardData
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * JSON 导出：总览 + 每日趋势 + 错词榜。
 *
 * 与 CSV 导出使用相同的保存位置策略：
 * Android 10+ 写入 MediaStore 的「下载/WordMemory」，低版本写应用专属目录。
 * 输出为带缩进的 UTF-8 JSON，字段名与 Provider 契约保持一致（驼峰）。
 */
object JsonExporter {

    private val fileTimeFormat = SimpleDateFormat("yyyyMMdd_HHmmss", Locale.CHINA)
    private val displayTimeFormat = SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.CHINA)

    fun export(context: Context, data: DashboardData): Result<String> = runCatching {
        val json = buildJson(data)
        val fileName = "wordmemory_stats_${fileTimeFormat.format(Date())}.json"

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            val values = ContentValues().apply {
                put(MediaStore.Downloads.DISPLAY_NAME, fileName)
                put(MediaStore.Downloads.MIME_TYPE, "application/json")
                put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/WordMemory")
                put(MediaStore.Downloads.IS_PENDING, 1)
            }
            val resolver = context.contentResolver
            val uri = resolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values)
                ?: error("无法创建下载文件")
            resolver.openOutputStream(uri)?.use { output ->
                output.write(json.toByteArray(Charsets.UTF_8))
            } ?: error("无法写入下载文件")
            values.clear()
            values.put(MediaStore.Downloads.IS_PENDING, 0)
            resolver.update(uri, values, null, null)
            "下载/WordMemory/$fileName"
        } else {
            val dir = context.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS) ?: context.filesDir
            if (!dir.exists()) dir.mkdirs()
            val file = File(dir, fileName)
            file.writeText(json, Charsets.UTF_8)
            file.absolutePath
        }
    }

    internal fun buildJson(data: DashboardData): String {
        val overview = data.overview
        val root = JSONObject()
        root.put("app", "WordMemory")
        root.put("exportedAt", displayTimeFormat.format(Date()))
        root.put(
            "overview",
            JSONObject().apply {
                put("totalWords", overview.totalWords)
                put("totalCards", overview.totalCards)
                put("learnedCards", overview.learnedCards)
                put("masteredCards", overview.masteredCards)
                put("dueCards", overview.dueCards)
                put("totalReviews", overview.totalReviews)
                put("correctReviews", overview.correctReviews)
                put("accuracy", round3(overview.accuracy))
                put("todayReviews", overview.todayReviews)
                put("todayAccuracy", round3(overview.todayAccuracy))
                put("streakDays", overview.streakDays)
                put("wrongCount", overview.wrongCount)
            }
        )
        root.put(
            "daily",
            JSONArray().apply {
                data.daily.forEach { point ->
                    put(
                        JSONObject().apply {
                            put("day", point.day)
                            put("reviews", point.reviews)
                            put("correct", point.correct)
                            put("accuracy", round3(point.accuracy))
                        }
                    )
                }
            }
        )
        root.put(
            "wrong",
            JSONArray().apply {
                data.wrong.forEach { item ->
                    put(
                        JSONObject().apply {
                            put("wordId", item.wordId)
                            put("headword", item.headword)
                            put("meaning", item.meaning)
                            put("wrongCount", item.wrongCount)
                        }
                    )
                }
            }
        )
        return root.toString(2)
    }

    private fun round3(value: Float): Double = (value * 1000.0).toInt() / 1000.0
}

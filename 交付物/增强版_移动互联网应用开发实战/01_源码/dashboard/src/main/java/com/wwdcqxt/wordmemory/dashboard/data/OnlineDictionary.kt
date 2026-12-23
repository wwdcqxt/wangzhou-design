package com.wwdcqxt.wordmemory.dashboard.data

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONArray
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder

/**
 * 伴生模块自己的联网功能：在线查词。
 *
 * 调用免费词典 API（Free Dictionary API，无需 API Key），
 * 与主 App 的「在线补充释义」使用同一数据源，但这里是看板 APK 独立发起的网络请求。
 * 失败时返回 Failure / NotFound，由界面提示，不影响看板其它功能。
 */
class OnlineDictionary {

    data class Meaning(
        val partOfSpeech: String,
        val definition: String
    )

    sealed interface Result {
        data class Success(
            val headword: String,
            val phonetic: String,
            val meanings: List<Meaning>
        ) : Result

        data object NotFound : Result
        data class Failure(val message: String) : Result
    }

    suspend fun lookup(word: String): Result = withContext(Dispatchers.IO) {
        val encoded = URLEncoder.encode(word.trim(), "UTF-8")
        var connection: HttpURLConnection? = null
        try {
            connection = (URL("$BASE_URL/$encoded").openConnection() as HttpURLConnection).apply {
                connectTimeout = TIMEOUT_MS
                readTimeout = TIMEOUT_MS
                requestMethod = "GET"
                setRequestProperty("Accept", "application/json")
            }
            when (val code = connection.responseCode) {
                HttpURLConnection.HTTP_OK ->
                    parseEntries(connection.inputStream.bufferedReader().readText())
                HttpURLConnection.HTTP_NOT_FOUND -> Result.NotFound
                else -> Result.Failure("服务返回异常（HTTP $code）")
            }
        } catch (e: IOException) {
            Result.Failure("网络不可用：${e.message ?: "连接失败"}")
        } catch (e: Exception) {
            Result.Failure("解析失败：${e.message ?: "未知错误"}")
        } finally {
            connection?.disconnect()
        }
    }

    /** 解析词典 API 的响应（internal 便于 JVM 单元测试） */
    internal fun parseEntries(raw: String): Result {
        val array = try {
            JSONArray(raw)
        } catch (e: Exception) {
            return Result.Failure("解析失败：${e.message ?: "响应格式不正确"}")
        }
        if (array.length() == 0) return Result.NotFound

        val first = array.optJSONObject(0) ?: return Result.Failure("解析失败：响应格式不正确")
        val headword = first.optString("word", "")
        val phonetic = first.optString("phonetic", "").ifBlank {
            first.optJSONArray("phonetics")
                ?.takeIf { it.length() > 0 }
                ?.optJSONObject(0)
                ?.optString("text", "")
                .orEmpty()
        }

        val meanings = mutableListOf<Meaning>()
        val meaningsArray = first.optJSONArray("meanings")
        if (meaningsArray != null) {
            for (i in 0 until meaningsArray.length()) {
                if (meanings.size >= MAX_MEANINGS) break
                val meaning = meaningsArray.optJSONObject(i) ?: continue
                val partOfSpeech = meaning.optString("partOfSpeech", "")
                val definitions = meaning.optJSONArray("definitions") ?: continue
                for (j in 0 until definitions.length()) {
                    if (meanings.size >= MAX_MEANINGS) break
                    val definition = definitions.optJSONObject(j) ?: continue
                    meanings += Meaning(partOfSpeech, definition.optString("definition", ""))
                }
            }
        }
        return Result.Success(headword = headword, phonetic = phonetic, meanings = meanings)
    }

    private companion object {
        const val BASE_URL = "https://api.dictionaryapi.dev/api/v2/entries/en"
        const val TIMEOUT_MS = 8_000
        const val MAX_MEANINGS = 4
    }
}

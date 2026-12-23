package com.wwdcqxt.wordmemory.dashboard.data

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * 在线查词解析逻辑单元测试（不发真实网络请求，只测响应解析）。
 */
class OnlineDictionaryTest {

    private val dictionary = OnlineDictionary()

    @Test
    fun `解析成功响应`() {
        val json = """
            [
              {
                "word": "abandon",
                "phonetic": "əˈbændən",
                "meanings": [
                  {
                    "partOfSpeech": "verb",
                    "definitions": [
                      {"definition": "To give up or relinquish control."},
                      {"definition": "To leave behind."}
                    ]
                  }
                ]
              }
            ]
        """.trimIndent()

        val result = dictionary.parseEntries(json)

        assertTrue(result is OnlineDictionary.Result.Success)
        result as OnlineDictionary.Result.Success
        assertEquals("abandon", result.headword)
        assertEquals("əˈbændən", result.phonetic)
        assertEquals(2, result.meanings.size)
        assertEquals("verb", result.meanings[0].partOfSpeech)
        assertEquals("To give up or relinquish control.", result.meanings[0].definition)
    }

    @Test
    fun `空数组视为未找到`() {
        assertEquals(OnlineDictionary.Result.NotFound, dictionary.parseEntries("[]"))
    }

    @Test
    fun `非法 JSON 返回失败`() {
        assertTrue(dictionary.parseEntries("not a json") is OnlineDictionary.Result.Failure)
    }

    @Test
    fun `最多保留 4 条释义`() {
        val definitions = (1..6).joinToString(",") { """{"definition":"def $it"}""" }
        val json = """[{"word":"test","meanings":[{"partOfSpeech":"noun","definitions":[$definitions]}]}]"""

        val result = dictionary.parseEntries(json)

        result as OnlineDictionary.Result.Success
        assertEquals(4, result.meanings.size)
        assertEquals("def 4", result.meanings[3].definition)
    }

    @Test
    fun `phonetic 为空时从 phonetics 数组取第一个非空文本`() {
        val json = """
            [{"word":"test","phonetics":[{"text":"/test/"}],
              "meanings":[{"partOfSpeech":"noun","definitions":[{"definition":"a trial"}]}]}]
        """.trimIndent()

        val result = dictionary.parseEntries(json)

        result as OnlineDictionary.Result.Success
        assertEquals("/test/", result.phonetic)
    }
}

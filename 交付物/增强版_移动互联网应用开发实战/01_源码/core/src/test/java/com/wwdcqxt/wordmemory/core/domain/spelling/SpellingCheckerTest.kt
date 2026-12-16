package com.wwdcqxt.wordmemory.core.domain.spelling

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * 拼写校验单元测试。
 */
class SpellingCheckerTest {

    @Test
    fun `忽略首尾空格与大小写`() {
        assertTrue(SpellingChecker.isCorrect("  Abandon  ", "abandon"))
    }

    @Test
    fun `空答案判错`() {
        assertFalse(SpellingChecker.isCorrect("   ", "abandon"))
    }

    @Test
    fun `拼写错误判错`() {
        assertFalse(SpellingChecker.isCorrect("abandonn", "abandon"))
    }

    @Test
    fun `多个空格会被压缩`() {
        assertTrue(SpellingChecker.isCorrect("give   up", "give up"))
    }

    @Test
    fun `首字母提示保留首字母其余下划线`() {
        assertEquals("a _ _ _ _ _ _", SpellingChecker.hint("abandon"))
    }

    @Test
    fun `单字母单词的提示是它本身`() {
        assertEquals("a", SpellingChecker.hint("a"))
    }
}

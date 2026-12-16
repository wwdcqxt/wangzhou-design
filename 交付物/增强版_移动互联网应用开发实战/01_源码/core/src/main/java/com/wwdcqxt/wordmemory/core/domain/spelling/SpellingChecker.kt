package com.wwdcqxt.wordmemory.core.domain.spelling

/**
 * 拼写校验与首字母提示（纯 Kotlin，便于单元测试）。
 *
 * 规则：
 * - 忽略首尾空格与大小写（"Abandon " 视为 "abandon"）；
 * - 连续空格压成一个空格；
 * - 空答案一律判错；
 * - 首字母提示：保留第一个字母，其余用 "_" 占位。
 */
object SpellingChecker {

    fun normalize(input: String): String =
        input.trim().lowercase().replace(Regex("\\s+"), " ")

    fun isCorrect(input: String, expected: String): Boolean {
        val normalized = normalize(input)
        return normalized.isNotEmpty() && normalized == normalize(expected)
    }

    fun hint(expected: String): String {
        val word = expected.trim()
        if (word.isEmpty()) return ""
        val rest = word.length - 1
        return if (rest <= 0) word else "${word.first()} ${"_ ".repeat(rest).trimEnd()}"
    }
}

package com.wwdcqxt.wordmemory.ui.spelling

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.wwdcqxt.wordmemory.core.data.entity.WordEntity
import com.wwdcqxt.wordmemory.core.data.repository.ReviewRepository
import com.wwdcqxt.wordmemory.core.data.repository.WordRepository
import com.wwdcqxt.wordmemory.core.domain.spelling.SpellingChecker
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

/**
 * 拼写练习 ViewModel：看中文释义写英文单词。
 *
 * - 普通模式：全库随机 10 题；
 * - 错题模式（wrongOnly=true）：只抽错题本里的单词；
 * - 校验逻辑在 core 的 [SpellingChecker]，忽略大小写与首尾空格；
 * - 拼错自动写入错题本（与选择题测试共用 wrong_records 表）。
 */
class SpellingViewModel(
    private val wrongOnly: Boolean,
    private val wordRepository: WordRepository,
    private val reviewRepository: ReviewRepository
) : ViewModel() {

    data class UiState(
        val loading: Boolean = true,
        val words: List<WordEntity> = emptyList(),
        val index: Int = 0,
        val checked: Boolean = false,
        val correct: Boolean? = null,
        val correctCount: Int = 0,
        val hintShown: Boolean = false,
        val finished: Boolean = false,
        val error: String? = null
    ) {
        val current: WordEntity? get() = words.getOrNull(index)
        val total: Int get() = words.size
    }

    private val _state = MutableStateFlow(UiState())
    val state = _state.asStateFlow()

    init {
        load()
    }

    private fun load() {
        viewModelScope.launch {
            _state.update { it.copy(loading = true, error = null) }
            runCatching {
                val pool = if (wrongOnly) {
                    reviewRepository.observeWrongWords().first().map { it.word }
                } else {
                    wordRepository.randomWords(MAX_POOL)
                }
                pool.distinctBy { it.id }
                    .filter { it.headword.isNotBlank() && it.meaning.isNotBlank() }
                    .shuffled()
                    .take(QUESTIONS_PER_ROUND)
            }.onSuccess { words ->
                _state.update {
                    UiState(
                        loading = false,
                        words = words,
                        index = 0,
                        checked = false,
                        correct = null,
                        correctCount = 0,
                        hintShown = false,
                        finished = false,
                        error = if (words.isEmpty()) "至少需要 1 个单词才能开始拼写" else null
                    )
                }
            }.onFailure { error ->
                _state.update { it.copy(loading = false, error = error.message ?: "生成题目失败") }
            }
        }
    }

    fun revealHint() {
        _state.update { it.copy(hintShown = true) }
    }

    fun check(answer: String) {
        val state = _state.value
        val word = state.current ?: return
        if (state.checked) return
        val ok = SpellingChecker.isCorrect(answer, word.headword)
        _state.update {
            it.copy(
                checked = true,
                correct = ok,
                correctCount = it.correctCount + if (ok) 1 else 0
            )
        }
        if (!ok) {
            viewModelScope.launch { reviewRepository.recordWrong(word.id) }
        }
    }

    fun next() {
        val state = _state.value
        if (!state.checked) return
        val nextIndex = state.index + 1
        if (nextIndex >= state.words.size) {
            _state.update { it.copy(finished = true) }
        } else {
            _state.update {
                it.copy(index = nextIndex, checked = false, correct = null, hintShown = false)
            }
        }
    }

    fun restart() = load()

    private companion object {
        const val MAX_POOL = 60
        const val QUESTIONS_PER_ROUND = 10
    }
}

package com.wwdcqxt.wordmemory.dashboard

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.wwdcqxt.wordmemory.dashboard.data.DashboardData
import com.wwdcqxt.wordmemory.dashboard.data.OnlineDictionary
import com.wwdcqxt.wordmemory.dashboard.data.StatsReader
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/**
 * 看板 ViewModel：
 * - 通过 StatsReader 读 ContentProvider，失败时把异常交给 UI 分类提示；
 * - 在线查词：调用免费词典 API（看板自身的联网功能），与统计数据互不影响。
 */
class DashboardViewModel(
    private val reader: StatsReader,
    private val dictionary: OnlineDictionary = OnlineDictionary()
) : ViewModel() {

    data class UiState(
        val loading: Boolean = true,
        val data: DashboardData? = null,
        val error: Throwable? = null,
        // 在线查词状态
        val lookupQuery: String = "",
        val lookupLoading: Boolean = false,
        val lookupResult: String? = null,
        val lookupError: String? = null
    )

    private val _state = MutableStateFlow(UiState())
    val state = _state.asStateFlow()

    private var lookupJob: Job? = null

    init {
        refresh()
    }

    fun refresh() {
        viewModelScope.launch {
            _state.update { it.copy(loading = true, error = null) }
            val result = withContext(Dispatchers.IO) { reader.load() }
            result.onSuccess { data ->
                _state.update { it.copy(loading = false, data = data) }
            }.onFailure { error ->
                _state.update { it.copy(loading = false, error = error) }
            }
        }
    }

    fun onLookupQueryChanged(value: String) {
        _state.update { it.copy(lookupQuery = value, lookupError = null) }
    }

    fun lookup() {
        val word = _state.value.lookupQuery.trim()
        if (word.isEmpty()) {
            _state.update { it.copy(lookupError = "请输入英文单词", lookupResult = null) }
            return
        }
        lookupJob?.cancel()
        lookupJob = viewModelScope.launch {
            _state.update { it.copy(lookupLoading = true, lookupError = null, lookupResult = null) }
            when (val result = dictionary.lookup(word)) {
                is OnlineDictionary.Result.Success -> {
                    val text = buildString {
                        append("音标：").append(result.phonetic.ifBlank { "—" })
                        if (result.meanings.isEmpty()) append("\n（暂无释义）")
                        result.meanings.forEachIndexed { index, meaning ->
                            append("\n${index + 1}. [${meaning.partOfSpeech}] ${meaning.definition}")
                        }
                    }
                    _state.update { it.copy(lookupLoading = false, lookupResult = text) }
                }

                OnlineDictionary.Result.NotFound -> {
                    _state.update {
                        it.copy(lookupLoading = false, lookupError = "词典中未找到「$word」")
                    }
                }

                is OnlineDictionary.Result.Failure -> {
                    _state.update { it.copy(lookupLoading = false, lookupError = result.message) }
                }
            }
        }
    }
}

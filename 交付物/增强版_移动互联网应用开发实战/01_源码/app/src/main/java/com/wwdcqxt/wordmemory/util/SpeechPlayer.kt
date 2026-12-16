package com.wwdcqxt.wordmemory.util

import android.content.Context
import android.speech.tts.TextToSpeech
import java.util.Locale

/**
 * 轻量 TTS 封装（Fragment 创建 / 释放）。
 *
 * 降级策略：初始化失败、缺少英语语言包或引擎报错时回调 onUnavailable，
 * 由界面提示「当前设备暂不支持发音」，其余功能不受影响、不崩溃。
 * 发音是离线能力，不依赖网络。
 */
class SpeechPlayer(
    context: Context,
    private val onUnavailable: () -> Unit
) {
    private var tts: TextToSpeech? = null
    private var ready = false
    private var failed = false
    private var pendingText: String? = null

    init {
        tts = TextToSpeech(context.applicationContext) { status ->
            if (status == TextToSpeech.SUCCESS) {
                val language = tts?.setLanguage(Locale.US)
                if (language == null ||
                    language == TextToSpeech.LANG_MISSING_DATA ||
                    language == TextToSpeech.LANG_NOT_SUPPORTED
                ) {
                    fail()
                } else {
                    ready = true
                    pendingText?.let { speakNow(it) }
                    pendingText = null
                }
            } else {
                fail()
            }
        }
    }

    fun speak(text: String) {
        val value = text.trim()
        if (value.isEmpty()) return
        when {
            failed -> onUnavailable()
            ready -> speakNow(value)
            else -> pendingText = value
        }
    }

    private fun speakNow(text: String) {
        val result = tts?.speak(text, TextToSpeech.QUEUE_FLUSH, null, "word_${System.nanoTime()}")
        if (result == TextToSpeech.ERROR) onUnavailable()
    }

    private fun fail() {
        failed = true
        ready = false
        pendingText = null
        onUnavailable()
    }

    fun shutdown() {
        tts?.stop()
        tts?.shutdown()
        tts = null
        ready = false
    }
}

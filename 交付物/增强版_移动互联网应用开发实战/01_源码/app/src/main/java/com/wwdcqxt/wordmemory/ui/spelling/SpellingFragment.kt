package com.wwdcqxt.wordmemory.ui.spelling

import android.graphics.Color
import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.view.inputmethod.EditorInfo
import android.widget.Toast
import androidx.core.view.isVisible
import androidx.fragment.app.Fragment
import androidx.fragment.app.viewModels
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.lifecycleScope
import androidx.lifecycle.repeatOnLifecycle
import androidx.navigation.fragment.findNavController
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import com.wwdcqxt.wordmemory.R
import com.wwdcqxt.wordmemory.core.domain.spelling.SpellingChecker
import com.wwdcqxt.wordmemory.databinding.FragmentSpellingBinding
import com.wwdcqxt.wordmemory.ui.common.appContainer
import com.wwdcqxt.wordmemory.ui.common.viewModelFactory
import kotlinx.coroutines.launch

/**
 * 拼写练习页：给出中文释义，输入英文单词，检查后给出正确答案。
 * 答错会进入错题本；结果用对话框展示。
 */
class SpellingFragment : Fragment() {

    private var _binding: FragmentSpellingBinding? = null
    private val binding get() = requireNotNull(_binding)

    private val wrongOnly: Boolean by lazy { requireArguments().getBoolean("wrongOnly", false) }

    private val viewModel: SpellingViewModel by viewModels {
        viewModelFactory {
            SpellingViewModel(
                wrongOnly = wrongOnly,
                wordRepository = appContainer.wordRepository,
                reviewRepository = appContainer.reviewRepository
            )
        }
    }

    private var resultDialog: androidx.appcompat.app.AlertDialog? = null

    override fun onCreateView(
        inflater: LayoutInflater,
        container: ViewGroup?,
        savedInstanceState: Bundle?
    ): View {
        _binding = FragmentSpellingBinding.inflate(inflater, container, false)
        return binding.root
    }

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        super.onViewCreated(view, savedInstanceState)

        binding.btnClose.setOnClickListener { findNavController().popBackStack() }
        binding.btnHint.setOnClickListener { viewModel.revealHint() }
        binding.btnCheck.setOnClickListener { submitAnswer() }
        binding.btnNext.setOnClickListener {
            binding.etAnswer.setText("")
            viewModel.next()
        }
        binding.etAnswer.setOnEditorActionListener { _, actionId, _ ->
            if (actionId == EditorInfo.IME_ACTION_DONE) {
                submitAnswer()
                true
            } else {
                false
            }
        }

        viewLifecycleOwner.lifecycleScope.launch {
            viewLifecycleOwner.repeatOnLifecycle(Lifecycle.State.STARTED) {
                viewModel.state.collect(::render)
            }
        }
    }

    private fun submitAnswer() {
        val answer = binding.etAnswer.text?.toString().orEmpty()
        if (answer.isBlank()) {
            Toast.makeText(requireContext(), R.string.spell_empty_input, Toast.LENGTH_SHORT).show()
            return
        }
        viewModel.check(answer)
    }

    private fun render(state: SpellingViewModel.UiState) {
        if (_binding == null) return

        binding.progressBar.isVisible = state.loading
        binding.tvError.isVisible = !state.loading && state.error != null && state.words.isEmpty()
        binding.tvError.text = state.error.orEmpty()
        binding.groupContent.isVisible = !state.loading && state.error == null

        if (state.finished) {
            if (resultDialog == null) showResultDialog(state)
            return
        } else {
            resultDialog = null
        }

        val current = state.current ?: return

        binding.tvProgress.text = getString(
            R.string.spell_question_format,
            state.index + 1,
            state.total
        )
        binding.tvMeaning.text = current.meaning
        binding.tvPhonetic.text = current.phonetic.ifBlank { " " }
        binding.tvHint.isVisible = state.hintShown
        if (state.hintShown) {
            binding.tvHint.text = getString(
                R.string.spell_hint_prefix,
                SpellingChecker.hint(current.headword)
            )
        }

        binding.etAnswer.isEnabled = !state.checked
        binding.btnCheck.isEnabled = !state.checked
        binding.btnHint.isEnabled = !state.checked && !state.hintShown
        binding.tilAnswer.isEnabled = !state.checked

        val checked = state.checked && state.correct != null
        binding.tvFeedback.isVisible = checked
        if (checked) {
            val ok = state.correct == true
            binding.tvFeedback.text = if (ok) {
                getString(R.string.spell_correct)
            } else {
                getString(R.string.spell_wrong, current.headword)
            }
            binding.tvFeedback.setTextColor(
                if (ok) Color.parseColor("#10B981") else Color.parseColor("#DC2626")
            )
        }

        binding.btnNext.isVisible = checked
        binding.btnNext.text = getString(
            if (state.index + 1 >= state.total) R.string.spell_finish else R.string.spell_next
        )
    }

    private fun showResultDialog(state: SpellingViewModel.UiState) {
        if (!isAdded) return
        val total = state.total
        val accuracy = if (total == 0) 0 else state.correctCount * 100 / total
        resultDialog = MaterialAlertDialogBuilder(requireContext())
            .setTitle(R.string.spell_result_title)
            .setMessage(getString(R.string.spell_result_format, state.correctCount, total, accuracy))
            .setCancelable(false)
            .setPositiveButton(R.string.spell_again) { dialog, _ ->
                dialog.dismiss()
                resultDialog = null
                if (_binding != null) binding.etAnswer.setText("")
                viewModel.restart()
            }
            .setNegativeButton(R.string.common_back) { dialog, _ ->
                dialog.dismiss()
                resultDialog = null
                findNavController().popBackStack()
            }
            .show()
    }

    override fun onDestroyView() {
        resultDialog?.dismiss()
        resultDialog = null
        _binding = null
        super.onDestroyView()
    }
}

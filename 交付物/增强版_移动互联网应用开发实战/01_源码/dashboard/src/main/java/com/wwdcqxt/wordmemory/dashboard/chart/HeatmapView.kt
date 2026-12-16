package com.wwdcqxt.wordmemory.dashboard.chart

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.util.AttributeSet
import android.util.TypedValue
import android.view.View
import androidx.core.content.ContextCompat
import com.wwdcqxt.wordmemory.dashboard.R
import java.util.Calendar

/**
 * 自绘学习热力图（最近 N 天，周一~周日排列）。
 *
 * 颜色分 5 档：0 次 / 1~2 次 / 3~5 次 / 6~9 次 / 10 次以上，
 * 数据由调用方补成连续的「日期 - 复习次数」，缺失日期为 0。
 * 不使用第三方图表库，全部用 Canvas.drawRoundRect 绘制。
 */
class HeatmapView @JvmOverloads constructor(
    context: Context,
    attrs: AttributeSet? = null,
    defStyleAttr: Int = 0
) : View(context, attrs, defStyleAttr) {

    private var points: List<Pair<String, Int>> = emptyList()
    private var rows = 1
    private var cellSize = 0f

    private val cellPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val textPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = ContextCompat.getColor(context, R.color.dash_text_secondary)
        textAlign = Paint.Align.CENTER
        textSize = sp(10f)
    }
    private val notePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = ContextCompat.getColor(context, R.color.dash_text_secondary)
        textSize = sp(10f)
    }
    private val heatColors = intArrayOf(
        ContextCompat.getColor(context, R.color.dash_heat_0),
        ContextCompat.getColor(context, R.color.dash_heat_1),
        ContextCompat.getColor(context, R.color.dash_heat_2),
        ContextCompat.getColor(context, R.color.dash_heat_3),
        ContextCompat.getColor(context, R.color.dash_heat_4)
    )
    private val rect = RectF()
    private val gap = dp(4f)
    private val padding = dp(4f)
    private val headerHeight = dp(18f)
    private val labelHeight = sp(16f)
    private val radius = dp(4f)

    fun setData(data: List<Pair<String, Int>>) {
        points = data
        val offset = points.firstOrNull()?.let { weekdayIndex(it.first) } ?: 0
        rows = ((offset + points.size + 6) / 7).coerceAtLeast(1)
        requestLayout()
        invalidate()
    }

    override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
        val width = MeasureSpec.getSize(widthMeasureSpec)
        val available = width - padding * 2
        cellSize = ((available - gap * 6) / 7f).coerceAtLeast(0f)
        val desiredHeight =
            (padding * 2 + headerHeight + rows * (cellSize + gap) - gap + labelHeight).toInt()
        setMeasuredDimension(width, resolveSize(desiredHeight, heightMeasureSpec))
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        if (points.isEmpty() || cellSize <= 0f) {
            notePaint.textAlign = Paint.Align.LEFT
            canvas.drawText("暂无学习数据", padding, padding + sp(14f), notePaint)
            return
        }

        val labels = arrayOf("一", "二", "三", "四", "五", "六", "日")
        labels.forEachIndexed { col, label ->
            val centerX = padding + col * (cellSize + gap) + cellSize / 2
            canvas.drawText(label, centerX, padding + sp(11f), textPaint)
        }

        val offset = weekdayIndex(points.first().first)
        val startY = padding + headerHeight
        points.forEachIndexed { index, (_, value) ->
            val slot = offset + index
            val col = slot % 7
            val row = slot / 7
            val left = padding + col * (cellSize + gap)
            val top = startY + row * (cellSize + gap)
            rect.set(left, top, left + cellSize, top + cellSize)
            cellPaint.color = heatColors[level(value)]
            canvas.drawRoundRect(rect, radius, radius, cellPaint)
        }

        // 底部：首日 / 末日
        val noteY = startY + rows * (cellSize + gap) - gap + sp(11f)
        notePaint.textAlign = Paint.Align.LEFT
        canvas.drawText(points.first().first.takeLast(5), padding, noteY, notePaint)
        notePaint.textAlign = Paint.Align.RIGHT
        canvas.drawText(points.last().first.takeLast(5), width - padding, noteY, notePaint)
    }

    private fun level(value: Int): Int = when {
        value <= 0 -> 0
        value <= 2 -> 1
        value <= 5 -> 2
        value <= 9 -> 3
        else -> 4
    }

    /** 返回该日期是周几：周一=0 … 周日=6 */
    private fun weekdayIndex(day: String): Int {
        val parts = day.split("-")
        val year = parts.getOrNull(0)?.toIntOrNull() ?: return 0
        val month = parts.getOrNull(1)?.toIntOrNull() ?: return 0
        val date = parts.getOrNull(2)?.toIntOrNull() ?: return 0
        val calendar = Calendar.getInstance().apply {
            clear()
            set(year, month - 1, date)
        }
        return (calendar.get(Calendar.DAY_OF_WEEK) + 5) % 7
    }

    private fun dp(value: Float): Float =
        TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, value, resources.displayMetrics)

    private fun sp(value: Float): Float =
        TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_SP, value, resources.displayMetrics)
}

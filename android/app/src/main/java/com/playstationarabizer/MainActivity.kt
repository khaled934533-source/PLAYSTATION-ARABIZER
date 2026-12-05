package com.playstationarabizer

import android.app.Activity
import android.content.Intent
import android.media.projection.MediaProjectionManager
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import android.view.Gravity
import android.view.ViewGroup
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import androidx.activity.ComponentActivity
import androidx.activity.result.contract.ActivityResultContracts

class MainActivity : ComponentActivity() {
    private lateinit var status: TextView
    private val projectionLauncher = registerForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { result ->
        if (result.resultCode == Activity.RESULT_OK && result.data != null) {
            val service = Intent(this, ScreenTranslateService::class.java).apply {
                putExtra(ScreenTranslateService.EXTRA_RESULT_CODE, result.resultCode)
                putExtra(ScreenTranslateService.EXTRA_RESULT_DATA, result.data)
            }
            startForegroundService(service)
            status.text = "الترجمة تعمل. افتح PS Remote Play وابدأ اللعب."
        } else {
            status.text = "لم يتم السماح بالتقاط الشاشة."
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(28, 32, 28, 32)
        }
        status = TextView(this).apply {
            text = "يعرض التطبيق ترجمة عربية عائمة للنص الإنجليزي الظاهر على الشاشة."
            textSize = 17f
            gravity = Gravity.CENTER
        }
        val start = Button(this).apply {
            text = "بدء الترجمة مع PS Remote Play"
            setOnClickListener { beginCapture() }
        }
        val stop = Button(this).apply {
            text = "إيقاف الترجمة"
            setOnClickListener {
                startService(Intent(this@MainActivity, ScreenTranslateService::class.java).apply {
                    action = ScreenTranslateService.ACTION_STOP
                })
                status.text = "تم طلب إيقاف الترجمة."
            }
        }
        layout.addView(status, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))
        layout.addView(start)
        layout.addView(stop)
        setContentView(layout)
    }

    private fun beginCapture() {
        if (!Settings.canDrawOverlays(this)) {
            status.text = "اسمح أولاً بالظهور فوق التطبيقات، ثم ارجع واضغط بدء."
            val intent = Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                Uri.parse("package:$packageName"))
            startActivity(intent)
            return
        }
        val manager = getSystemService(MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
        projectionLauncher.launch(manager.createScreenCaptureIntent())
    }
}

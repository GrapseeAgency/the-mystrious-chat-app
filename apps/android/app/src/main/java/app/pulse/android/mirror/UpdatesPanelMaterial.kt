package app.pulse.android.mirror

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.LayoutDirection

// A bounded radius for a reading window, not a percent-of-window circle. Keep
// the theme's deliberate chips, filters, buttons, and other apps' panels untouched.
internal val UpdatesReaderPanelShape = RoundedCornerShape(28.dp)

// Keep one optical grid on every phone. This mark is decorative; the row is the only action.
private const val ResultMarkSize = 16
private const val ResultMarkRail = 26

@Composable
internal fun UpdatesReaderResultRow(author: String, preview: String, open: () -> Unit) {
    val colors=MaterialTheme.colorScheme
    val quiet=if(app.pulse.ui.LocalPulseHighContrast.current) colors.onSurface else colors.onSurfaceVariant
    Column(Modifier.fillMaxWidth().heightIn(min=64.dp).clip(RoundedCornerShape(12.dp))
        .clickable(role=Role.Button,onClick=open).padding(horizontal=12.dp,vertical=10.dp),
        verticalArrangement=Arrangement.spacedBy(3.dp)) {
        // Reserve the mark only in the author line. Even with large text or a long name
        // the preview keeps the same full reading width and the controls don't switch form.
        Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,
            horizontalArrangement=Arrangement.spacedBy(8.dp)){
            Text(author,modifier=Modifier.weight(1f),style=MaterialTheme.typography.titleSmall,
                fontWeight=FontWeight.SemiBold,color=colors.onSurface)
            Box(Modifier.size(ResultMarkRail.dp),contentAlignment=Alignment.Center){
                UpdateResultMark(quiet)
            }
        }
        Text(preview,modifier=Modifier.fillMaxWidth(),style=MaterialTheme.typography.bodyMedium,
            fontWeight=FontWeight.Normal,color=quiet,maxLines=3,overflow=TextOverflow.Ellipsis)
    }
}

@Composable
private fun UpdateResultMark(color:Color){
    val rtl=LocalLayoutDirection.current==LayoutDirection.Rtl
    Canvas(Modifier.size(ResultMarkSize.dp)){
        val u=size.minDimension/16f
        fun point(x:Float,y:Float)=Offset((if(rtl)16f-x else x)*u,y*u)
        val tail=point(3.15f,8f)
        val tip=point(12.4f,8f)
        val shoulderTop=point(8.8f,4.5f)
        val shoulderBottom=point(8.8f,11.5f)
        drawLine(color,tail,tip,strokeWidth=1.45f*u,cap=StrokeCap.Round)
        drawPath(Path().apply{
            moveTo(shoulderTop.x,shoulderTop.y)
            lineTo(tip.x,tip.y)
            lineTo(shoulderBottom.x,shoulderBottom.y)
        },color,style=Stroke(width=1.45f*u,cap=StrokeCap.Round,join=StrokeJoin.Round))
    }
}

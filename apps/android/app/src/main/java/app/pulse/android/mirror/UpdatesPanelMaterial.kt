package app.pulse.android.mirror

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp

// A bounded radius for a reading window, not a percent-of-window circle. Keep
// the theme's deliberate chips, filters, buttons, and other apps' panels untouched.
internal val UpdatesReaderPanelShape = RoundedCornerShape(28.dp)

@Composable
internal fun UpdatesReaderResultRow(author: String, preview: String, open: () -> Unit) {
    val colors=MaterialTheme.colorScheme
    Column(Modifier.fillMaxWidth().heightIn(min=64.dp).clip(RoundedCornerShape(12.dp))
        .clickable(role=Role.Button,onClick=open).padding(horizontal=12.dp,vertical=10.dp),
        verticalArrangement=Arrangement.spacedBy(3.dp)) {
        Text(author,style=MaterialTheme.typography.labelLarge,fontWeight=FontWeight.SemiBold,color=colors.onSurface)
        Text(preview,style=MaterialTheme.typography.bodyMedium,fontWeight=FontWeight.Normal,
            color=if(app.pulse.ui.LocalPulseHighContrast.current) colors.onSurface else colors.onSurfaceVariant,
            maxLines=3,overflow=TextOverflow.Ellipsis)
    }
}

package app.pulse.feature.calls

/** The count is just a maximum. FlowRow can wrap earlier for actual localized labels. */
internal fun callControlsPerRow(contentWidthDp: Float, fontScale: Float): Int = when {
    contentWidthDp < 178f -> 1
    contentWidthDp < 275f || fontScale >= 1.3f -> 2
    else -> 3
}

package app.pulse.domain.model

/** Only constructed after the repository validates an exact terminal refusal. */
class StoryUploadExpired : IllegalStateException("The upload expired. Your edits are kept. Tap Post to upload again.")

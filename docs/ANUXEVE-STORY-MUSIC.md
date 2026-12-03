# Story soundtracks

Story publication accepts `music` = `none`, `dawn`, `tide` or `starlight`. Music requires a stable publication identity and the additive `prisma/patches/anuxeve-story-music.sql` migration. The story and soundtrack are committed together; replay must match the soundtrack. Existing clients and stories default to silence. All three clients expose selection, local original ambient previews and explicit viewer playback. No external audio catalog, automatic playback, arbitrary audio URL, uploaded track or licensed music is implied. The current viewer remains five seconds; full-length track timelines and video mixing remain future work. Migration has not been applied and implementation has not been built or tested.

## Native video stories

Android and iOS publish the selected soundtrack with the existing owned MP4 and durable story receipt. In the authenticated story viewer, listeners can explicitly play or stop that track. It loops while the video remains open; the original audio is ducked only while the track is audible and restored on stop. Pause, interruption and navigation end music playback. The original MP4 is unchanged; the mix is not baked into exported media.

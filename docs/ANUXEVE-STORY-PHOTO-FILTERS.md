# Story photo filters

The three composers expose Original, Warm, Cool, and Mono. Filters operate on the bounded original prepared JPEG rather than accumulating transformations. A successful upload commits the actual processed JPEG and its preview together; failed replacements preserve the previous confirmed photo. Posting is disabled during replacement and account changes invalidate pending operations. The server stores the resulting image using the existing story upload contract, so older clients display the same edited pixels without a new wire format. Original uploads and superseded filtered drafts can remain until the existing media cleanup process runs. The filters are photo-only; video filters, story stickers and licensed music are separate work. Native and web color engines can differ slightly in rounding and color management.

## Native video filters

Android and iOS can publish Original, Warm, Cool, or Mono on an uploaded MP4. The server validates and persists that selection beside the existing story media and rejects a replay with a different filter. Viewers apply the filter to actual decoded video pixels with Android's texture compositor or an iOS Core Image video composition. Captions, stickers, and audio are not color-filtered. The source MP4 is untouched; the effect is not baked into gallery exports.

package main

import (
	"context"
	"encoding/json"
	"errors"
	"math"
	"os"
	"os/exec"
	"path/filepath"
	"strconv"
	"time"
)

type updatesVideoInfo struct {
	Format struct {
		Duration string `json:"duration"`
	} `json:"format"`
	Streams []struct {
		Codec       string `json:"codec_name"`
		Kind        string `json:"codec_type"`
		Width       int    `json:"width"`
		Height      int    `json:"height"`
		Disposition struct {
			Cover int `json:"attached_pic"`
		} `json:"disposition"`
	} `json:"streams"`
}

func inspectUpdatesVideo(ctx context.Context, path string) (float64, updatesVideoInfo, error) {
	var info updatesVideoInfo
	cmd := exec.CommandContext(ctx, "ffprobe", "-v", "error", "-max_alloc", "67108864",
		"-protocol_whitelist", "file", "-enable_drefs", "0", "-probesize", "1048576", "-analyzeduration", "2000000",
		"-f", "mov", "-i", path, "-show_entries", "format=duration:stream=codec_name,codec_type,width,height:stream_disposition=attached_pic", "-of", "json")
	raw, err := cmd.Output()
	if err != nil {
		return 0, info, err
	}
	if len(raw) > 65536 || json.Unmarshal(raw, &info) != nil || len(info.Streams) > 4 {
		return 0, info, errors.New("invalid video structure")
	}
	dur, err := strconv.ParseFloat(info.Format.Duration, 64)
	if err != nil || math.IsNaN(dur) || math.IsInf(dur, 0) || dur <= 0 || dur > 45.25 {
		return 0, info, errors.New("invalid video duration")
	}
	var videos, audios int
	for _, st := range info.Streams {
		switch st.Kind {
		case "video":
			videos++
			if st.Disposition.Cover != 0 || st.Width < 2 || st.Height < 2 || st.Width > 3840 || st.Height > 3840 || int64(st.Width)*int64(st.Height) > 8294400 ||
				!oneOf(st.Codec, "h264", "hevc", "av1", "mpeg4") {
				return 0, info, errors.New("unsupported video track")
			}
		case "audio":
			audios++
			if !oneOf(st.Codec, "aac", "mp3", "alac", "opus") {
				return 0, info, errors.New("unsupported audio track")
			}
		}
	}
	if videos != 1 || audios > 1 {
		return 0, info, errors.New("unsupported video track layout")
	}
	return dur, info, nil
}

func processUpdatesVideo(parent context.Context, raw []byte) (video, poster []byte, durationMS int, err error) {
	if _, err = exec.LookPath("ffmpeg"); err != nil {
		return nil, nil, 0, fail(503, "Video processing is not available.")
	}
	if _, err = exec.LookPath("ffprobe"); err != nil {
		return nil, nil, 0, fail(503, "Video processing is not available.")
	}
	raw, err = stripStoryMP4UserMetadata(raw)
	if err != nil {
		return nil, nil, 0, fail(415, "Invalid MP4 container.")
	}
	ctx, cancel := context.WithTimeout(parent, 17*time.Second)
	defer cancel()
	dir, err := os.MkdirTemp("", "anuxeve-updates-video-")
	if err != nil {
		return nil, nil, 0, err
	}
	defer os.RemoveAll(dir)
	input, clip, cover := filepath.Join(dir, "source.mp4"), filepath.Join(dir, "clip.mp4"), filepath.Join(dir, "poster.jpg")
	if err = os.WriteFile(input, raw, 0600); err != nil {
		return nil, nil, 0, err
	}
	duration, _, err := inspectUpdatesVideo(ctx, input)
	if err != nil || duration > 45 {
		return nil, nil, 0, fail(415, "Use a supported MP4 video of at most 45 seconds.")
	}
	cmd := exec.CommandContext(ctx, "ffmpeg", "-nostdin", "-v", "error", "-max_alloc", "67108864", "-filter_threads", "1",
		"-threads", "1", "-protocol_whitelist", "file", "-enable_drefs", "0", "-f", "mov", "-i", input,
		"-map", "0:v:0", "-map", "0:a:0?", "-map_metadata", "-1", "-map_chapters", "-1", "-sn", "-dn",
		"-vf", "scale=720:720:force_original_aspect_ratio=decrease:force_divisible_by=2,fps=30,format=yuv420p",
		"-c:v", "libx264", "-preset", "veryfast", "-profile:v", "main", "-threads", "1", "-b:v", "1250k", "-maxrate", "1500k", "-bufsize", "3000k",
		"-c:a", "aac", "-ac", "2", "-b:a", "96k", "-movflags", "+faststart", "-fs", "10485760", "-f", "mp4", clip)
	if err = cmd.Run(); err != nil {
		if ctx.Err() != nil {
			return nil, nil, 0, fail(503, "Video processing timed out. Try a shorter clip.")
		}
		return nil, nil, 0, fail(422, "The video could not be processed.")
	}
	actual, info, err := inspectUpdatesVideo(ctx, clip)
	if err != nil || actual+0.30 < duration {
		return nil, nil, 0, fail(422, "The video could not be processed in full.")
	}
	for _, s := range info.Streams {
		if s.Kind == "video" && (s.Codec != "h264" || s.Width > 720 || s.Height > 720) {
			return nil, nil, 0, fail(422, "Invalid video output.")
		}
	}
	st, err := os.Stat(clip)
	if err != nil || st.Size() < 1 || st.Size() > perFileLimit {
		return nil, nil, 0, fail(422, "Invalid video output size.")
	}
	video, err = os.ReadFile(clip)
	if err != nil {
		return nil, nil, 0, err
	}
	video, err = stripStoryMP4UserMetadata(video)
	if err != nil {
		return nil, nil, 0, fail(422, "Invalid video output.")
	}
	cmd = exec.CommandContext(ctx, "ffmpeg", "-nostdin", "-v", "error", "-max_alloc", "67108864", "-filter_threads", "1",
		"-threads", "1", "-protocol_whitelist", "file", "-enable_drefs", "0", "-f", "mov", "-i", clip,
		"-frames:v", "1", "-map_metadata", "-1", "-vf", "scale=480:480:force_original_aspect_ratio=decrease:force_divisible_by=2",
		"-q:v", "4", "-threads", "1", "-f", "image2", cover)
	if err = cmd.Run(); err != nil {
		return nil, nil, 0, fail(422, "The video preview could not be prepared.")
	}
	st, err = os.Stat(cover)
	if err != nil || st.Size() < 1 || st.Size() > 262144 {
		return nil, nil, 0, fail(422, "Invalid video preview.")
	}
	poster, err = os.ReadFile(cover)
	if err != nil {
		return nil, nil, 0, err
	}
	if !validNativeMedia("image/jpeg", poster) {
		return nil, nil, 0, fail(422, "Invalid video preview.")
	}
	return video, poster, int(math.Round(actual * 1000)), nil
}

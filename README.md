# Video adapter for the S12 and S13 maintenance preview

This adapter requires the paired core commit 89430304e2090c22fe02c949786a25dc4e7f08d4. Keep these two checkouts next to one another. Use Git and Python 3.12 or newer from a new working directory.

    git clone --branch v0.2.0-preview.2 --depth 1 https://github.com/Khazix0616/visual-reverse-engineering.git core
    git clone --branch v0.2.0-preview.2 --depth 1 https://github.com/Khazix0616/video-production-workbench.git Video
    cd Video
    git -C ../core rev-parse HEAD
    python ../core/preview_cli.py doctor
    python ../core/preview_cli.py fetch light-motion --target ../core/assets

Use [the visual catalog](https://github.com/Khazix0616/visual-reverse-engineering/tree/89430304e2090c22fe02c949786a25dc4e7f08d4/examples) to select a registered ID. The adapter rejects a mismatched core. To restore offline, add --offline followed by a folder containing the original named ZIP files to each fetch command.

本次只更新既有预览范围。安装前请核对核心提交和资产摘要。实际播放仍有掉帧风险。完整协议、历史项目及第三方素材未随附。

## Run the test

Requires FFprobe from a compatible FFmpeg installation. Put it on PATH or add --ffprobe followed by the executable path. Inspect the full 240-frame presentation timeline and the codec, frame size and color matrix of an original silent component.

    python verify_clip.py ../core ../core/assets "S13 dynamic red light"
    python verify_clip.py ../core ../core/assets s13-combined-gold

Decoding does not demonstrate smooth presentation. The core preview has measured headless playback drops. Review normal-speed motion on the actual target and check audio sync separately after editing. No full scene editor or third-party footage is included.

## Rollback and rights

Retain the matching checkout pair, core.lock.json and verified downloads. Restore them together to roll back. Stop on integrity failure. Code is MIT. Original preview visuals by Khazix0616 use CC BY 4.0. Keep the linked notices and disclose changes.

## Timed playback check

Set PLAYWRIGHT_ENTRY to the installed Playwright index.mjs, VISUAL_EDGE_EXE to Edge and FFPROBE to ffprobe. Use trusted workbench MP4s only. Run the following with a fresh output prefix. Set VPI_LOOP=1 for two complete cycles of a looping component. Leave it unset for a one-shot film.

    node inspect-playback.mjs receipt clip.mp4

The local file passes through the browser AVC decoder and a full-size 2D canvas at its original 60 Hz timestamps. Inspect gaps above 25 ms, lateness beyond one frame, decoder starvation and elapsed time in the JSON trace. This checks submission to the canvas. Check physical scanout, audio and native video element playback independently.

## Compare native playback paths

Set FFMPEG to the path of your FFmpeg executable. Use a different, absent output directory for every run. Use once for a linear clip. Use loop only for cyclic material. Use continuous to make a local two-cycle stream copy with FFmpeg and check both cycles against the original compressed packets and PTS. The extra MP4 is diagnostic and can increase disk usage. The input is preserved.

    node native-playback.mjs native-test loop ../core/assets/light-motion/gold-combined.mp4
    node native-playback.mjs contiguous-test continuous ../core/assets/light-motion/gold-combined.mp4

Inspect native.json. The final tuple gives total, dropped and corrupted frames. The changes array records each observed counter change with the current media time. Callback gaps on their own cannot establish a dropped video frame. On the test host, loop seeks and startup showed losses. Continuous playback avoided the seek but still showed losses at startup or during playback. Physical display performance remains unverified.

The canvas inspector reports gaps above 25 ms and delays above one frame, separately for animation timestamps and draw completion. It warms up the canvas before starting the media clock. It never changes playback rate or intentionally omits a late frame. These checks are separate from native playback.

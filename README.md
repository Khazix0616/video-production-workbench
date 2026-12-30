# Video adapter for the S12 and S13 production release

This adapter requires the paired core commit 893a4be72130e23ab5ac2d1dd945f2260aecbc3d. Keep these two checkouts next to one another. Use Git and Python 3.12 or newer from a new working directory.

    git clone --branch v1.0.0 --depth 1 https://github.com/Khazix0616/visual-reverse-engineering.git core
    git clone --branch v1.0.0 --depth 1 https://github.com/Khazix0616/video-production-workbench.git Video
    cd Video
    git -C ../core rev-parse HEAD
    python ../core/preview_cli.py doctor
    python ../core/preview_cli.py fetch light-motion --target ../core/assets

Use [the visual catalog](https://github.com/Khazix0616/visual-reverse-engineering/tree/893a4be72130e23ab5ac2d1dd945f2260aecbc3d/examples) to select a registered ID. The adapter rejects a mismatched core. To restore offline, add --offline followed by a folder containing the original named ZIP files to each fetch command.

本次只更新既有预览范围。安装前请核对核心提交和资产摘要。实际播放仍有掉帧风险。完整协议、历史项目及第三方素材未随附。

## Run the test

Requires FFprobe from a compatible FFmpeg installation. Put it on PATH or add --ffprobe followed by the executable path. Inspect the full 240-frame presentation timeline and the codec, frame size and color matrix of an original silent component.

    python verify_clip.py ../core ../core/assets "S13 dynamic red light"
    python verify_clip.py ../core ../core/assets s13-combined-gold

Decoding does not demonstrate smooth presentation. The earlier preview has measured headless playback drops. Review normal-speed motion on the actual target and check audio sync separately after editing. No full scene editor or third-party footage is included.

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


## Windows production workbench

Use Node 24, Python 3.12, Edge, FFmpeg and FFprobe, OpenCV, NumPy and Pillow. Set FFPROBE and VISUAL_BROWSER_EXE to verified absolute executable paths when necessary. Install the required engine from the public package locks.

    npm ci --prefix environment/remotion --ignore-scripts --no-audit --no-fund
    npm ci --prefix environment/openfilm --ignore-scripts --no-audit --no-fund
    python job.py openfilm-version
    python job.py create --engine remotion --neutral --id my-job
    python job.py validate tests/production-jobs/my-job
    python job.py run tests/production-jobs/my-job

Use --engine openfilm for the second engine. The original template starts with neutral content and a shared frame clock. Replace the content in your project. Selected source assets require explicit license and source review. Keep target jobs and Studio state private. Check technical-qa.json and the final visual review independently. The Remotion build requests BT.709 explicitly. Inspect the actual stream before grading it.

## S12 source entry

Keep the paired core v1.0.0 checkout. Run `python -B scripts/resolve_central.py --workflow s12-title-card` from the Video repository. The resolver verifies the core source lock, the current engine and the selected skill and workflow instructions. Without options it still returns the public asset catalog.

For a browser host, import `mountWorkflow` from `../core/s12/engine/workflows.mjs` and pass the returned ID, an owned host element, the host Three.js module and original content options. The six IDs are s12-cinematic-typography, s12-title-card, s12-pickem-transition, s12-lower-third, s12-motion-grammar and s12-visual-integration. The three retired fabric routes remain rejected. The source lookup does not certify rendering on a particular target.

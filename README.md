# Video workbench · adapter preview

[Visual gallery / 应用示例](https://github.com/Khazix0616/visual-reverse-engineering/tree/07698847df9a2ca7d5bff9ab2f060a6d6de2568a/examples) · [Asset notices](https://github.com/Khazix0616/visual-reverse-engineering/blob/07698847df9a2ca7d5bff9ab2f060a6d6de2568a/NOTICE.md)

Limited prerelease. This repository tests one connection to an exact VisualCore commit. It excludes private inputs, full production workflows, the five production protocols and parity certification.

本预览只验证受限适配链。使用固定版本的核心资源，保留署名及许可。历史项目及完整工作台不在本版范围内。

## Setup

Run from this checkout with Git and Python 3.12. Use a new sibling folder for the core. The adapter checks the commit and hashes of consumed code and assets.

    git clone --depth 1 --branch v0.1.0-preview.1 https://github.com/Khazix0616/visual-reverse-engineering.git ../core
    git -C ../core rev-parse HEAD

Expected commit 07698847df9a2ca7d5bff9ab2f060a6d6de2568a.

    python ../core/preview_cli.py fetch light-motion --target ../core/assets

## Run the test

Requires FFprobe from a compatible FFmpeg installation. Put it on PATH or add --ffprobe followed by the executable path. Inspect the full 240-frame presentation timeline and the codec, frame size and color matrix of an original silent component.

    python verify_clip.py ../core ../core/assets "S13 dynamic red light"
    python verify_clip.py ../core ../core/assets s13-combined-gold

Decoding does not demonstrate smooth presentation. The core preview has measured headless playback drops. Review normal-speed motion on the actual target and check audio sync separately after editing. No full scene editor or third-party footage is included.

## Rollback and rights

Retain the matching checkout pair, core.lock.json and verified downloads. Restore them together to roll back. Stop on integrity failure. Code is MIT. Original preview visuals by Khazix0616 use CC BY 4.0. Keep the linked notices and disclose changes.

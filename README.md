# Mobile Camera Capture, Image Resizing, and Video Compression Pipelines (Luồng Chụp ảnh Camera Mobile, Đổi kích thước Ảnh và Nén Video)

> **Category / Danh mục:** Mobile, Desktop & Extensions | **Repository:** `vbc-official/mob-camera-media-compression` | **License:** MIT

- **EN:** Designs memory-safe mobile camera capture, EXIF-aware image resizing, and hardware-accelerated video compression pipelines for reliable uploads.
- **VI:** **Luồng Chụp ảnh Camera Mobile, Đổi kích thước Ảnh và Nén Video** - Thiết kế luồng chụp camera tiết kiệm bộ nhớ, đổi kích thước ảnh giữ nguyên EXIF và nén video tăng tốc phần cứng để tải lên ổn định.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Mobile Camera Capture, Image Resizing, and Video Compression Pipelines** (**Luồng Chụp ảnh Camera Mobile, Đổi kích thước Ảnh và Nén Video**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Implementing in-app photo/video capture with CameraX, AVFoundation, or react-native-vision-camera.
- Preventing OutOfMemory (OOM) crashes when processing 12MP-48MP camera photos.
- Compressing user-generated videos before multipart or presigned S3 upload.

**Sample Prompts (EN / VI):**
- *"Use `mob-camera-media-compression` to execute Mobile Camera Capture, Image Resizing, and Video Compression Pipelines for my current project."*
- *"Áp dụng skill `mob-camera-media-compression` (Luồng Chụp ảnh Camera Mobile, Đổi kích thước Ảnh và Nén Video) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Mobile Camera Capture, Image Resizing, and Video Compression Pipelines."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Normalize EXIF orientation and strip sensitive GPS/device metadata unless explicitly needed.
- Downsample images at decode time rather than loading full-resolution bitmaps into memory.
- Use hardware-accelerated transcoding (AVAssetExportSession / MediaCodec) and stream uploads from disk.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Media Types & Limits** | Supported photo/video formats, max duration, max resolution, and target file size. |
| **Camera Features** | Flash, zoom, aspect ratio, QR/barcode scanning, or background upload needs. |
| **Privacy Requirements** | Whether EXIF GPS coordinates and camera serial metadata must be stripped. |
| **Upload Architecture** | Presigned URLs, chunked/resumable uploads (tus/S3 multipart), and retry rules. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Media Types & Limits": "<Supported photo/video formats, max duration, max>",
  "Camera Features": "<Flash, zoom, aspect ratio, QR/barcode scanning, >",
  "Privacy Requirements": "<Whether EXIF GPS coordinates and camera serial m>",
  "Upload Architecture": "<Presigned URLs, chunked/resumable uploads (tus/S>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Configure Permission-Safe Camera Capture
  - Request camera and microphone permissions gracefully with clear fallback UI for denied/restricted states.
  - Bind camera preview lifecycle to active screen visibility to avoid battery drain and hardware locks.

### Step 2: Implement Memory-Safe Image Processing
  - Decode images with target bounds (e.g., max 1920px longest edge) using inSampleSize or CGImageSourceCreateThumbnailAtIndex.
  - Apply EXIF orientation transform, re-encode as JPEG/WebP (quality 80-85%), and strip GPS EXIF tags.

### Step 3: Implement Hardware Video Compression
  - Transcode captured video to H.264/HEVC MP4 (e.g., 720p/1080p, 2-5 Mbps) using native hardware encoders.
  - Generate a lightweight poster thumbnail and extract duration/dimensions for immediate UI feedback.

### Step 4: Stream Resumable Uploads and Clean Temp Files
  - Upload compressed files directly from disk streams using background-capable transfer sessions.
  - Delete temporary cache files immediately after upload confirmation or LRU eviction.

### Step 5: Stress-Test on Low-RAM Devices
  - Test burst photo capture and 4K-to-1080p video compression on 2-3 GB RAM Android devices.
  - Verify orientation correctness for portrait, landscape, and front-facing mirror captures.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Target image upload size: <= 500 KB-1.5 MB at 1600-2048px max dimension and 80-85% JPEG/WebP quality.
- Target mobile video bitrate: 2.5-4.0 Mbps for 1080p30 H.264, 1.2-2.0 Mbps for 720p30.
- Never hold raw uncompressed RGBA bitmaps of multiple camera frames in JS/Dart/JVM heap.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Rotating images visually via EXIF tags instead of baking orientation into pixels, causing sideways uploads on web.
- [!] Leaving hundreds of megabytes of temporary captured videos in app cache directories.
- [!] Uploading raw 48MP ProRAW/HEIC or 4K60 video over cellular without compression.

### Verification Checklist
- [ ] Lifecycle-bound camera capture flow with permission handling.
- [ ] EXIF-normalized, metadata-stripped image resizing pipeline.
- [ ] Hardware-accelerated video transcoding and thumbnail generator.
- [ ] Disk-streamed upload integration with temp-file cleanup.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/mob-camera-media-compression.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\mob-camera-media-compression` (Windows) or `~/.gemini/config/plugins/mob-camera-media-compression` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/mob-camera-media-compression/` into `.agents/skills/mob-camera-media-compression` or `.claude/skills/mob-camera-media-compression`.

### Repository Layout / Cấu trúc tệp
```text
mob-camera-media-compression/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/mob-camera-media-compression/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).

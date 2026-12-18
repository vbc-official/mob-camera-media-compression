---
name: mob-camera-media-compression
description: >-
  Use when: Implementing in-app photo/video capture with CameraX, AVFoundation, or react-native-vision-camera. Designs memory-safe mobile camera capture, EXIF-aware image resizing, and hardware-accelerated video compression pipelines for reliable uploads. Produces: Lifecycle-bound camera capture flow with permission handling. | Kích hoạt khi cần: Luồng Chụp ảnh Camera Mobile, Đổi kích thước Ảnh và Nén Video - Thiết kế luồng chụp camera tiết kiệm bộ nhớ, đổi kích thước ảnh giữ nguyên EXIF và nén video tăng tốc phần cứng để tải lên ổn định..
---

# Mobile Camera Capture, Image Resizing, and Video Compression Pipelines (Luồng Chụp ảnh Camera Mobile, Đổi kích thước Ảnh và Nén Video)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Mobile, Desktop & Extensions | **Repository:** `vbc-official/mob-camera-media-compression`
> **VI Summary:** Thiết kế luồng chụp camera tiết kiệm bộ nhớ, đổi kích thước ảnh giữ nguyên EXIF và nén video tăng tốc phần cứng để tải lên ổn định.

## 1. When to Use / Khi nào kích hoạt
- Implementing in-app photo/video capture with CameraX, AVFoundation, or react-native-vision-camera.
- Preventing OutOfMemory (OOM) crashes when processing 12MP-48MP camera photos.
- Compressing user-generated videos before multipart or presigned S3 upload.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Normalize EXIF orientation and strip sensitive GPS/device metadata unless explicitly needed.
- Downsample images at decode time rather than loading full-resolution bitmaps into memory.
- Use hardware-accelerated transcoding (AVAssetExportSession / MediaCodec) and stream uploads from disk.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Media Types & Limits** | Supported photo/video formats, max duration, max resolution, and target file size. |
| **Camera Features** | Flash, zoom, aspect ratio, QR/barcode scanning, or background upload needs. |
| **Privacy Requirements** | Whether EXIF GPS coordinates and camera serial metadata must be stripped. |
| **Upload Architecture** | Presigned URLs, chunked/resumable uploads (tus/S3 multipart), and retry rules. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Target image upload size: <= 500 KB-1.5 MB at 1600-2048px max dimension and 80-85% JPEG/WebP quality.
- Target mobile video bitrate: 2.5-4.0 Mbps for 1080p30 H.264, 1.2-2.0 Mbps for 720p30.
- Never hold raw uncompressed RGBA bitmaps of multiple camera frames in JS/Dart/JVM heap.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Rotating images visually via EXIF tags instead of baking orientation into pixels, causing sideways uploads on web.
- [!] Leaving hundreds of megabytes of temporary captured videos in app cache directories.
- [!] Uploading raw 48MP ProRAW/HEIC or 4K60 video over cellular without compression.

### Verification Checklist
- [ ] Lifecycle-bound camera capture flow with permission handling.
- [ ] EXIF-normalized, metadata-stripped image resizing pipeline.
- [ ] Hardware-accelerated video transcoding and thumbnail generator.
- [ ] Disk-streamed upload integration with temp-file cleanup.

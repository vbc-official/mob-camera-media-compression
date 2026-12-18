#!/usr/bin/env python3
"""Python runner and input validator for mob-camera-media-compression."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "086",
  "slug": "mob-camera-media-compression",
  "title": "Mobile Camera Capture, Image Resizing, and Video Compression Pipelines",
  "description": "Designs memory-safe mobile camera capture, EXIF-aware image resizing, and hardware-accelerated video compression pipelines for reliable uploads.",
  "category": "Mobile, Desktop & Extensions",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Media Types & Limits",
      "detail": "Supported photo/video formats, max duration, max resolution, and target file size."
    },
    {
      "field": "Camera Features",
      "detail": "Flash, zoom, aspect ratio, QR/barcode scanning, or background upload needs."
    },
    {
      "field": "Privacy Requirements",
      "detail": "Whether EXIF GPS coordinates and camera serial metadata must be stripped."
    },
    {
      "field": "Upload Architecture",
      "detail": "Presigned URLs, chunked/resumable uploads (tus/S3 multipart), and retry rules."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Configure Permission-Safe Camera Capture",
      "actions": [
        "Request camera and microphone permissions gracefully with clear fallback UI for denied/restricted states.",
        "Bind camera preview lifecycle to active screen visibility to avoid battery drain and hardware locks."
      ]
    },
    {
      "stepTitle": "Implement Memory-Safe Image Processing",
      "actions": [
        "Decode images with target bounds (e.g., max 1920px longest edge) using inSampleSize or CGImageSourceCreateThumbnailAtIndex.",
        "Apply EXIF orientation transform, re-encode as JPEG/WebP (quality 80-85%), and strip GPS EXIF tags."
      ]
    },
    {
      "stepTitle": "Implement Hardware Video Compression",
      "actions": [
        "Transcode captured video to H.264/HEVC MP4 (e.g., 720p/1080p, 2-5 Mbps) using native hardware encoders.",
        "Generate a lightweight poster thumbnail and extract duration/dimensions for immediate UI feedback."
      ]
    },
    {
      "stepTitle": "Stream Resumable Uploads and Clean Temp Files",
      "actions": [
        "Upload compressed files directly from disk streams using background-capable transfer sessions.",
        "Delete temporary cache files immediately after upload confirmation or LRU eviction."
      ]
    },
    {
      "stepTitle": "Stress-Test on Low-RAM Devices",
      "actions": [
        "Test burst photo capture and 4K-to-1080p video compression on 2-3 GB RAM Android devices.",
        "Verify orientation correctness for portrait, landscape, and front-facing mirror captures."
      ]
    }
  ],
  "rules": [
    "Target image upload size: <= 500 KB-1.5 MB at 1600-2048px max dimension and 80-85% JPEG/WebP quality.",
    "Target mobile video bitrate: 2.5-4.0 Mbps for 1080p30 H.264, 1.2-2.0 Mbps for 720p30.",
    "Never hold raw uncompressed RGBA bitmaps of multiple camera frames in JS/Dart/JVM heap."
  ],
  "pitfalls": [
    "Rotating images visually via EXIF tags instead of baking orientation into pixels, causing sideways uploads on web.",
    "Leaving hundreds of megabytes of temporary captured videos in app cache directories.",
    "Uploading raw 48MP ProRAW/HEIC or 4K60 video over cellular without compression."
  ],
  "checklist": [
    "Lifecycle-bound camera capture flow with permission handling.",
    "EXIF-normalized, metadata-stripped image resizing pipeline.",
    "Hardware-accelerated video transcoding and thumbnail generator.",
    "Disk-streamed upload integration with temp-file cleanup."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

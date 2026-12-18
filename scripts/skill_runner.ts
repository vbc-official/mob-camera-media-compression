import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}

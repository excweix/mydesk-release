#!/usr/bin/env python3
"""Apply MyDesk source changes on top of the CrossDesk fork checkout."""
from pathlib import Path


def patch(path, replacements):
    p = Path(path)
    if not p.exists():
        raise SystemExit(f"missing file: {path}")
    s = p.read_text(encoding="utf-8")
    original = s
    for old, new in replacements:
        if old not in s:
            if new in s:
                continue
            raise SystemExit(f"pattern not found in {path}: {old[:90]!r}")
        s = s.replace(old, new, 1)
    if s != original:
        p.write_text(s, encoding="utf-8")
        print("patched", path)
    else:
        print("already patched", path)


patch("apps/desktop/src/gui/runtime/gui_runtime.cpp", [
    (
        "  // MiniRTC selects the available hardware backend and falls back to software.\n"
        "  params_.hardware_acceleration = true;",
        "  // Decode H.264 in software with Cisco OpenH264, matching KuKu Remote's\n"
        "  // OpenH264 software decoder instead of the Windows D3D11/WMF hardware path.\n"
        "  params_.hardware_acceleration = false;",
    ),
    (
        "  preferred_video_codec_ = config_center_->GetPreferredVideoCodec();",
        "  // OpenH264 decodes H.264 Annex-B; negotiate H.264 with the remote peer.\n"
        "  preferred_video_codec_ = MiniRtcVideoCodec::H264Only;",
    ),
])

patch("apps/desktop/src/gui/application/gui_application.cpp", [
    (
        "    MiniRtcConnectionParams params{};\n"
        "    params.video_codec = config_center_->GetPreferredVideoCodec();\n"
        "    params.hardware_acceleration = true;",
        "    MiniRtcConnectionParams params{};\n"
        "    params.video_codec = MiniRtcVideoCodec::H264Only;\n"
        "    params.hardware_acceleration = false;",
    ),
])

patch("apps/desktop/src/platform/windows/gui/application/local_host_application.cpp", [
    (
        "          const int codec = message.value(\"codec\", message.value(\"av1\", false) ? 1 : 0);\n"
        "          if (peer_ && turn >= 0 && turn <= 3 && codec >= 0 &&\n"
        "              codec <= static_cast<int>(MiniRtcVideoCodec::H264Only)) {\n"
        "            MiniRtcConnectionParams params{};\n"
        "            params.video_codec = static_cast<MiniRtcVideoCodec>(codec);\n"
        "            params.hardware_acceleration = message.value(\"hardware_acceleration\", true);",
        "          // Match KuKu Remote's OpenH264 software H.264 decoding path.\n"
        "          const int codec = static_cast<int>(MiniRtcVideoCodec::H264Only);\n"
        "          if (peer_ && turn >= 0 && turn <= 3 && codec >= 0 &&\n"
        "              codec <= static_cast<int>(MiniRtcVideoCodec::H264Only)) {\n"
        "            MiniRtcConnectionParams params{};\n"
        "            params.video_codec = MiniRtcVideoCodec::H264Only;\n"
        "            params.hardware_acceleration = false;",
    ),
])

doc = Path("MYDESK.md")
if not doc.exists():
    doc.write_text("# MyDesk\n\nMyDesk is a CrossDesk fork with OpenH264 software H.264 decoding (KuKu Remote Lite style).\n", encoding="utf-8")
    print("wrote MYDESK.md")

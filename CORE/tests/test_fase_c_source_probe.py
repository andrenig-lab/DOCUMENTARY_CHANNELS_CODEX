from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "verify_vox_export_against_fase_c.py"
SPEC = importlib.util.spec_from_file_location("verify_vox_export_against_fase_c", SCRIPT_PATH)
assert SPEC and SPEC.loader
PROBE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PROBE)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class FaseCSourceProbeAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "planning").mkdir()
        (self.root / "narration").mkdir()
        (self.root / "assets").mkdir()
        (self.root / "narration" / "CH001.wav").write_bytes(b"synthetic-audio")
        (self.root / "assets" / "AS001.png").write_bytes(b"synthetic-image")
        self.audio_hash = _sha(b"synthetic-audio")
        self.asset_hash = _sha(b"synthetic-image")
        self.manifest = {
            "schema_version": "1.1.0-candidate",
            "channel_id": "GLOBAL_DOSSIERS_TEST_CHANNEL",
            "source_handoff_id": "HANDOFF_SYNTHETIC_A_B",
            "chapters": [{"chapter_id": "CH001", "audio_sha256": self.audio_hash}],
            "asset_manifest_path": "planning/asset_manifest.csv",
        }
        with (self.root / "planning" / "asset_manifest.csv").open(
            "w", newline="", encoding="utf-8"
        ) as stream:
            writer = csv.DictWriter(stream, fieldnames=["asset_id", "sha256"])
            writer.writeheader()
            writer.writerow({"asset_id": "AS001", "sha256": self.asset_hash})
        self._write_manifest()
        self.audit = {
            "classification": PROBE.SYNTHETIC_CLASSIFICATION,
            "exporter": "VOX_BC_EXPORTER_v1.1.0",
            "channel_id": self.manifest["channel_id"],
            "source_handoff_id": self.manifest["source_handoff_id"],
            "delivery_manifest_sha256": PROBE.sha256_file(self.root / "delivery_manifest.json"),
            "audio_hashes": {"CH001": self.audio_hash},
            "asset_hashes": {"AS001": self.asset_hash},
        }
        self._write_audit()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def _write_manifest(self) -> None:
        (self.root / "delivery_manifest.json").write_text(
            json.dumps(self.manifest), encoding="utf-8"
        )

    def _write_audit(self) -> None:
        (self.root / "handoff_audit.json").write_text(
            json.dumps(self.audit), encoding="utf-8"
        )

    def test_accepts_current_vox_exporter_v1_1_0_and_asset_hashes(self) -> None:
        manifest, audit = PROBE.validate_delivery_package(self.root)
        self.assertEqual(manifest["schema_version"], "1.1.0-candidate")
        self.assertEqual(audit["exporter"], "VOX_BC_EXPORTER_v1.1.0")

    def test_accepts_legacy_vox_exporter_v1_0_0_without_optional_cross_links(self) -> None:
        self.manifest.pop("channel_id")
        self.manifest.pop("source_handoff_id")
        self._write_manifest()
        self.audit["exporter"] = "VOX_BC_EXPORTER_v1.0.0"
        self.audit.pop("channel_id")
        self.audit.pop("source_handoff_id")
        self.audit.pop("asset_hashes")
        self.audit["delivery_manifest_sha256"] = PROBE.sha256_file(self.root / "delivery_manifest.json")
        self._write_audit()
        _, audit = PROBE.validate_delivery_package(self.root)
        self.assertEqual(audit["exporter"], "VOX_BC_EXPORTER_v1.0.0")

    def test_rejects_unknown_exporter_version(self) -> None:
        self.audit["exporter"] = "VOX_BC_EXPORTER_v2.0.0"
        self._write_audit()
        with self.assertRaisesRegex(ValueError, "Unsupported Vox exporter"):
            PROBE.validate_delivery_package(self.root)

    def test_rejects_non_synthetic_delivery(self) -> None:
        self.audit["classification"] = "REAL_EPISODE"
        self._write_audit()
        with self.assertRaisesRegex(ValueError, "Refusing non-synthetic"):
            PROBE.validate_delivery_package(self.root)

    def test_rejects_delivery_manifest_hash_mismatch(self) -> None:
        self.audit["delivery_manifest_sha256"] = "0" * 64
        self._write_audit()
        with self.assertRaisesRegex(ValueError, "delivery_manifest_sha256"):
            PROBE.validate_delivery_package(self.root)

    def test_rejects_audio_hash_mismatch(self) -> None:
        self.audit["audio_hashes"] = {"CH001": "0" * 64}
        self._write_audit()
        with self.assertRaisesRegex(ValueError, "audio_hashes"):
            PROBE.validate_delivery_package(self.root)

    def test_rejects_asset_hash_mismatch(self) -> None:
        self.audit["asset_hashes"] = {"AS001": "0" * 64}
        self._write_audit()
        with self.assertRaisesRegex(ValueError, "asset_hashes"):
            PROBE.validate_delivery_package(self.root)

    def test_rejects_channel_or_handoff_identity_mismatch(self) -> None:
        self.audit["channel_id"] = "OTHER_CHANNEL"
        self._write_audit()
        with self.assertRaisesRegex(ValueError, "channel_id"):
            PROBE.validate_delivery_package(self.root)

    def test_rejects_asset_manifest_path_traversal(self) -> None:
        self.manifest["asset_manifest_path"] = "../asset_manifest.csv"
        self._write_manifest()
        self.audit["delivery_manifest_sha256"] = PROBE.sha256_file(self.root / "delivery_manifest.json")
        self._write_audit()
        with self.assertRaisesRegex(ValueError, "Unsafe asset_manifest_path"):
            PROBE.validate_delivery_package(self.root)


if __name__ == "__main__":
    unittest.main()

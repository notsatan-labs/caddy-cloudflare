import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "versions", Path(__file__).parents[1] / "scripts/resolve_versions.py"
)

versions = importlib.util.module_from_spec(spec)
spec.loader.exec_module(versions)


class VersionSelectionTests(unittest.TestCase):
    def test_stable_versions_are_sorted_numerically(self):
        self.assertEqual(
            versions.stable_max(
                ["2.9.9", "2.10.0", "2.11.0-rc1", "alpine"], versions.VERSION
            ),
            "2.10.0",
        )
        self.assertEqual(
            versions.stable_max(["v0.2.9", "v0.2.10", "v1.0.0-beta"], versions.MODULE),
            "v0.2.10",
        )

    @patch.object(versions, "request")
    def test_module_checks_later_pages_for_the_highest_stable_tag(self, request):
        request.side_effect = [
            [{"name": f"v0.1.{n}"} for n in range(100)],
            [{"name": "v0.2.10"}, {"name": "v1.0.0-rc1"}],
        ]
        self.assertEqual(versions.cf_module_version(), "v0.2.10")
        self.assertEqual(request.call_count, 2)
        self.assertEqual(
            request.call_args_list[1].args[0],
            f"{versions.GITHUB}/repos/caddy-dns/cloudflare/tags?per_page=100&page=2",
        )

    def test_incomplete_images_are_not_ready(self):
        images = [
            {"os": "linux", "architecture": arch, "status": "active"}
            for arch in ("amd64", "arm64")
        ]
        self.assertTrue(versions.image_ready({"images": images}))
        self.assertFalse(versions.image_ready({"images": images[:1]}))
        images[1]["status"] = "inactive"
        self.assertFalse(versions.image_ready({"images": images}))

    @patch.object(versions, "request")
    def test_checks_only_first_page_and_waits_for_latest_image(self, request):
        request.side_effect = [
            {
                "results": [
                    {"name": "2.9.9"},
                    {"name": "2.10.0"},
                    {"name": "2.99.0-rc1"},
                ],
                "next": "page2",
            },
            {"images": [{"os": "linux", "architecture": "amd64", "status": "active"}]},
            None,
        ]
        self.assertIsNone(versions.caddy_version())
        self.assertEqual(request.call_count, 3)
        self.assertEqual(
            request.call_args_list[0].args[0],
            f"{versions.HUB}?page_size=100&ordering=last_updated",
        )
        self.assertEqual(request.call_args_list[1].args[0], f"{versions.HUB}/2.10.0")
        self.assertEqual(
            request.call_args_list[2].args[0], f"{versions.HUB}/2.10.0-builder"
        )


if __name__ == "__main__":
    unittest.main()

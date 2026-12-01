import os
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = REPO_ROOT / "tools"
sys.path.insert(0, str(TOOLS_DIR))

import task_guard  # noqa: E402

try:
    from PIL import Image
    import image_compositor  # noqa: E402

    HAS_PIL = True
except ImportError:
    HAS_PIL = False


class TestTaskGuard(unittest.TestCase):
    def test_creates_backup_and_blocks_excessive_shrinkage(self):
        with tempfile.TemporaryDirectory() as tmp:
            task_path = Path(tmp) / "task.md"
            backup_path = Path(tmp) / "task_backup.md"

            original = "\n".join(f"- [ ] Task item number {i}" for i in range(1, 11))
            task_path.write_text(original, encoding="utf-8")

            # 1. Initial sync creates task_backup.md
            rc_init = task_guard.inspect_tasks(tmp)
            self.assertEqual(rc_init, 0)
            self.assertTrue(backup_path.exists())
            self.assertEqual(backup_path.read_text(encoding="utf-8"), original)

            # 2. Shrinking task.md by >30% triggers alert (exit 1) and preserves backup
            truncated = "- [ ] Task item number 1\n- [ ] Task item number 2\n"
            task_path.write_text(truncated, encoding="utf-8")

            rc_alert = task_guard.inspect_tasks(tmp)
            self.assertEqual(rc_alert, 1)
            self.assertEqual(backup_path.read_text(encoding="utf-8"), original)

    def test_allows_normal_incremental_edit(self):
        with tempfile.TemporaryDirectory() as tmp:
            task_path = Path(tmp) / "task.md"
            backup_path = Path(tmp) / "task_backup.md"

            v1 = "\n".join(f"- [ ] Step {i}" for i in range(1, 11))
            task_path.write_text(v1, encoding="utf-8")
            self.assertEqual(task_guard.inspect_tasks(tmp), 0)

            v2 = v1.replace("- [ ] Step 1", "- [x] Step 1") + "\n- [ ] Step 11"
            task_path.write_text(v2, encoding="utf-8")
            self.assertEqual(task_guard.inspect_tasks(tmp), 0)
            self.assertEqual(backup_path.read_text(encoding="utf-8"), v2)


@unittest.skipUnless(HAS_PIL, "Pillow is not installed")
class TestImageCompositor(unittest.TestCase):
    def test_defringe_and_badge_rendering(self):
        # Synthetic 100x100 white studio background with centered dark square
        img = Image.new("RGBA", (100, 100), (255, 255, 255, 255))
        for x in range(30, 70):
            for y in range(30, 70):
                img.putpixel((x, y), (20, 40, 30, 255))

        cleaned = image_compositor.defringe_image(img, erode_pixels=1)
        self.assertLess(cleaned.width, 100)
        self.assertLess(cleaned.height, 100)
        self.assertGreater(cleaned.width, 20)

        badge = image_compositor.create_badge("SOLAR KIT", icon_type="bolt")
        self.assertGreater(badge.width, 40)
        self.assertGreater(badge.height, 15)

        canvas = Image.new("RGBA", (300, 150), (18, 30, 26, 255))
        image_compositor.add_contact_shadow(canvas, 50, 100, 100, 20)
        image_compositor.draw_plus_connector(canvas, 150, 75)
        self.assertEqual(canvas.size, (300, 150))


if __name__ == "__main__":
    unittest.main()

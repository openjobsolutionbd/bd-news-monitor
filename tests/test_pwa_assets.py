import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"


class PwaAssetsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((PUBLIC / "manifest.json").read_text(encoding="utf-8"))
        cls.worker = (PUBLIC / "sw.js").read_text(encoding="utf-8")
        cls.page = (PUBLIC / "index.html").read_text(encoding="utf-8")

    def test_manifest_has_standalone_scope_and_start_url(self):
        self.assertEqual(self.manifest["start_url"], "./")
        self.assertEqual(self.manifest["scope"], "./")
        self.assertEqual(self.manifest["display"], "standalone")
        self.assertIn("standalone", self.manifest["display_override"])

    def test_all_manifest_icons_exist(self):
        for icon in self.manifest["icons"]:
            with self.subTest(icon=icon["src"]):
                self.assertTrue((PUBLIC / icon["src"]).is_file())
                self.assertIn(icon["purpose"], ("any", "maskable"))

    def test_worker_caches_only_its_own_version_family(self):
        self.assertIn("const CACHE_PREFIX = 'khoborer-khata-shell-';", self.worker)
        self.assertIn("key.startsWith(CACHE_PREFIX)", self.worker)
        self.assertNotIn(".filter(key => key !== CACHE_VERSION)", self.worker)

    def test_news_json_is_never_served_from_cache(self):
        news_rule = self.worker.index("url.pathname.endsWith('/news.json')")
        fetch_rule = self.worker.index("event.respondWith(fetch(request))", news_rule)
        self.assertLess(news_rule, fetch_rule)
        self.assertNotIn("news.json", self.worker[self.worker.index("const SHELL_ASSETS"):self.worker.index("].map")])

    def test_install_ui_supports_native_and_manual_install(self):
        self.assertIn("beforeinstallprompt", self.page)
        self.assertIn("appinstalled", self.page)
        self.assertIn("Add to Home Screen", self.page)
        self.assertIn("pwa-install-btn", self.page)
        self.assertIn("navigator.maxTouchPoints > 1", self.page)

    def test_offline_message_does_not_expose_raw_error(self):
        self.assertIn("ইন্টারনেট সংযোগ পাওয়া যাচ্ছে না", self.page)
        self.assertNotIn("news.json লোড করা যায়নি। ' + err", self.page)


if __name__ == "__main__":
    unittest.main()

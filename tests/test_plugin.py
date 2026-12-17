"""Structura marketplace-ului și a pluginului, plus verificarea că nu au rămas valori de brand."""
import json
import os
import re
import sys
import tempfile
import shutil
import unittest

from helpers import PLUGIN, ROOT, SKILLS

sys.path.insert(0, os.path.join(ROOT, "tools"))
import check_no_brand_values as checker  # noqa: E402

# Agenții care lucrează după profil și interviul care îl completează (US-P10-05).
AGENT_SKILLS = ["social-media-video", "social-media-carusel", "social-media-publicare", "social-media-analist"]
INTERVIEW_SKILL = "interviu-profil-brand"
SKILL_NAMES = AGENT_SKILLS + [INTERVIEW_SKILL]
PROFILE_GROUPS = ["company", "visualIdentity", "video", "carousels", "textsAndTone", "publishing"]
MINIMUM_FIELDS = ["company.name", "company.description", "visualIdentity.logo", "visualIdentity.colors",
                  "textsAndTone.tone"]

# Uneltele MCP pe care le pot folosi skill-urile: cele din aplicație (modulul mcp) și cele din
# contractul profilului brandului (P10). Un skill nu are voie să ceară alte unelte.
KNOWN_TOOLS = {
    "list_brands", "list_social_connections", "open_file_upload", "register_content", "list_library_items",
    "list_files", "schedule_post", "reschedule_post", "cancel_post", "list_posts", "retry_post_target",
    "abandon_post_target", "confirm_post_target_published", "get_post_analytics", "get_best_posting_times",
    "list_content_awaiting_approval", "get_brand_profile", "save_brand_profile_group", "get_brand_profile_file_url",
    "get_file_url",
}
# Skill-urile care folosesc fișierele din profil (logo, fonturi, outro).
FILE_SKILLS = ["social-media-video", "social-media-carusel"]
# Stocarea e generică (contractul P10, 12.12 (2)): `storage` e id-ul furnizorului cum îl dă aplicația
# (`list_files`, din AITEH Accounts): azi `google_drive` sau `sharepoint`, iar `local` doar în dezvoltare.
# Skill-urile nu folosesc id-uri inventate și nu presupun un singur furnizor.
REAL_STORAGE_IDS = {"google_drive", "sharepoint", "local"}
INVENTED_STORAGE_IDS = re.compile(r"\bgdrive\b|\bg_drive\b|\bgoogledrive\b|onedrive|one drive|dropbox", re.IGNORECASE)
STORAGE_ID_CANDIDATES = re.compile(r"`(google_drive|sharepoint|local|gdrive|onedrive|drive|g_drive|googledrive)`")
TOOL_LIKE = re.compile(r"`((?:list|get|open|register|schedule|reschedule|cancel|retry|abandon|confirm|save)_[a-z_]+)`")


def read(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as fh:
        return fh.read()


class MarketplaceTests(unittest.TestCase):
    def test_marketplace_lists_the_plugin_with_a_relative_source(self):
        market = json.loads(read(ROOT, ".claude-plugin", "marketplace.json"))
        for key in ("name", "owner", "plugins"):
            self.assertIn(key, market)
        self.assertIn("name", market["owner"])
        entry = market["plugins"][0]
        self.assertTrue(entry["source"].startswith("./"))
        self.assertNotIn("..", entry["source"])
        self.assertTrue(os.path.isdir(os.path.join(ROOT, entry["source"])))
        manifest = json.loads(read(ROOT, entry["source"], ".claude-plugin", "plugin.json"))
        self.assertEqual(entry["name"], manifest["name"])
        self.assertNotIn("version", entry)  # versiunea stă doar în plugin.json
        self.assertTrue(manifest.get("version"))

    def test_mcp_connector_has_fixed_https_url(self):
        # directorul Anthropic cere o adresă https fixă, fără variabile de mediu
        mcp = json.loads(read(PLUGIN, ".mcp.json"))
        server = mcp["mcpServers"]["aiteh-social"]
        self.assertEqual(server["type"], "http")
        self.assertTrue(server["url"].startswith("https://"))
        self.assertNotIn("$", server["url"])

    def test_no_top_level_bin_directory(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN, "bin")))


class SkillTests(unittest.TestCase):
    def test_each_skill_has_frontmatter_matching_its_folder(self):
        self.assertEqual(sorted(os.listdir(SKILLS)), sorted(SKILL_NAMES))
        for name in SKILL_NAMES:
            text = read(SKILLS, name, "SKILL.md")
            m = re.match(r"^---\nname: (.+)\ndescription: (.+)\n---\n", text)
            self.assertIsNotNone(m, name)
            self.assertEqual(m.group(1).strip('"'), name)

    def test_each_skill_reads_the_brand_profile_first(self):
        for name in SKILL_NAMES:
            text = read(SKILLS, name, "SKILL.md")
            self.assertIn("`list_brands`", text, name)
            self.assertIn("`get_brand_profile`", text, name)

    def test_agents_send_an_incomplete_profile_to_the_app_or_the_interview(self):
        for name in AGENT_SKILLS:
            text = read(SKILLS, name, "SKILL.md")
            self.assertIn("complete: false", text, name)
            self.assertIn(f"`{INTERVIEW_SKILL}`", text, name)
            self.assertIn("în aplicație", text, name)

    def test_skills_use_only_known_mcp_tools(self):
        for name in SKILL_NAMES:
            used = set(TOOL_LIKE.findall(read(SKILLS, name, "SKILL.md")))
            self.assertEqual(used - KNOWN_TOOLS, set(), name)

    def test_profile_files_come_from_the_download_link_tool(self):
        for name in FILE_SKILLS:
            text = read(SKILLS, name, "SKILL.md")
            self.assertIn("`get_brand_profile_file_url`", text, name)
            self.assertIn("5 minute", text, name)
            for code in ("brand_profile.file_not_set", "storage.not_connected", "storage.reconnect_required",
                         "storage.not_found", "storage.unavailable", "connectUrl"):
                self.assertIn(code, text, f"{name}: {code}")

    def test_client_files_come_from_the_zone_with_the_file_link_tool(self):
        # Filmările brute și imaginile clientului se iau din zonă cu `get_file_url` (aplicația 0.2.3),
        # nu se judecă după miniatură și nu i se cer omului din nou.
        for name in FILE_SKILLS:
            text = read(SKILLS, name, "SKILL.md")
            for needed in ("`list_files`", "`get_file_url`", "`thumbnailUrl`", "5 minute",
                           "storage.not_found", "storage.not_downloadable", "connectUrl"):
                self.assertIn(needed, text, f"{name}: {needed}")
        video = read(SKILLS, "social-media-video", "SKILL.md")
        for code in ("storage.not_a_file", "storage.unavailable"):
            self.assertIn(code, video, code)

    def test_interview_asks_only_what_is_missing_and_saves_whole_groups(self):
        text = read(SKILLS, INTERVIEW_SKILL, "SKILL.md")
        for needed in ("`save_brand_profile_group`", "`missingRequired`", "`missingOptional`", "`defaultsApplied`",
                       "`storageLinked`", "înlocuiește", "nu se mai întreabă", "rezumat"):
            self.assertIn(needed, text, needed)
        for group in PROFILE_GROUPS:
            self.assertIn(f"`{group}`", text, group)
        # Întâi câmpurile minime, în ordinea din story.
        order = [text.index(f"`{field}`") for field in MINIMUM_FIELDS]
        self.assertEqual(order, sorted(order))
        for field in ("languageByNetwork", "contentPillars"):
            self.assertIn(field, text, field)

    def test_interview_keeps_its_state_in_the_profile_not_in_local_files(self):
        text = read(SKILLS, INTERVIEW_SKILL, "SKILL.md")
        self.assertIn("Starea interviului e profilul", text)
        self.assertIn("Nu ții fișiere locale", text)

    def test_interview_uses_real_files_from_the_linked_storage(self):
        text = read(SKILLS, INTERVIEW_SKILL, "SKILL.md")
        for needed in ("`list_files`", "`open_file_upload`", "Nu inventezi o referință", "connectUrl",
                       "`get_brand_profile_file_url`"):
            self.assertIn(needed, text, needed)

    def test_interview_explains_validation_errors(self):
        text = read(SKILLS, INTERVIEW_SKILL, "SKILL.md")
        for code in ("brand_profile.invalid_value", "brand_profile.unknown_field", "workspace.permission_denied",
                     "subscription.inactive", "storage.unavailable", "`expected`", "reîntrebi"):
            self.assertIn(code, text, code)

    def test_skills_use_only_real_storage_ids(self):
        files = [os.path.join(ROOT, "README.md")]
        for dirpath, _, names in os.walk(PLUGIN):
            files += [os.path.join(dirpath, n) for n in names if n.endswith((".md", ".json", ".py"))]
        for path in files:
            text = read(path)
            self.assertIsNone(INVENTED_STORAGE_IDS.search(text), os.path.relpath(path, ROOT))
            self.assertEqual(set(STORAGE_ID_CANDIDATES.findall(text)) - REAL_STORAGE_IDS, set(),
                             os.path.relpath(path, ROOT))

    def test_skills_naming_a_storage_name_both_providers(self):
        for name in SKILL_NAMES:
            text = read(SKILLS, name, "SKILL.md")
            if "Google Drive" in text or "SharePoint" in text:
                self.assertIn("Google Drive sau SharePoint", text, name)

    def test_interview_reads_the_storage_id_from_list_files(self):
        text = read(SKILLS, INTERVIEW_SKILL, "SKILL.md")
        self.assertIn("`storage` e câmpul `storage` din răspunsul `list_files`", text)
        for needed in ("`google_drive`", "`sharepoint`", "nu presupui că stocarea e Google Drive"):
            self.assertIn(needed, text, needed)
        self.assertNotIn("întrebi pe client ce serviciu de stocare", text)

    def test_colors_are_read_by_role(self):
        for name in FILE_SKILLS:
            text = read(SKILLS, name, "SKILL.md")
            for role in ("primary", "secondary", "accent", "text"):
                self.assertIn(f"`role: {role}`", text, f"{name}: {role}")

    def test_texts_follow_the_language_of_each_network_and_the_pillars(self):
        for name in SKILL_NAMES:
            self.assertIn("languageByNetwork", read(SKILLS, name, "SKILL.md"), name)
        for name in ("social-media-video", "social-media-carusel", "social-media-analist"):
            self.assertIn("contentPillars", read(SKILLS, name, "SKILL.md"), name)

    def test_no_em_or_en_dashes_in_texts_for_people(self):
        files = [os.path.join(ROOT, "README.md")]
        for dirpath, _, names in os.walk(PLUGIN):
            files += [os.path.join(dirpath, n) for n in names if n.endswith((".md", ".json"))]
        for path in files:
            if os.path.exists(path):
                self.assertNotRegex(read(path), "[–—]", os.path.relpath(path, ROOT))


class BrandValueTests(unittest.TestCase):
    def test_plugin_has_no_brand_values(self):
        self.assertEqual(checker.find_problems(PLUGIN), [])

    def test_checker_catches_hardcoded_brand_values(self):
        tmp = tempfile.mkdtemp()
        try:
            with open(os.path.join(tmp, "script.py"), "w", encoding="utf-8") as fh:
                fh.write('BLUE = "#0092FF"\nASS = "&H00814503"\nFONT = "Avenir RO"\nMOV = (82, 69, 138)\nGREY = (30, 30, 30)\n')
            with open(os.path.join(tmp, "SKILL.md"), "w", encoding="utf-8") as fh:
                fh.write("Carusel Fă-o singur vs. Cu BizAITEH, programat în Metricool. Culoare #034581.\n"
                         "Agentul AITEH.\nSubstituent permis: #RRGGBB, produsul AITEH Social, pluginul aiteh-social.\n")
            problems = "\n".join(checker.find_problems(tmp))
            for expected in ("#0092FF", "&H00814503", "Avenir", "BizAITEH", "Metricool", "#034581", "(82, 69, 138)",
                             "Fă-o singur", "„AITEH” în afara numelui produsului"):
                self.assertIn(expected, problems)
            self.assertNotIn("SKILL.md:3", problems)
            self.assertNotIn("(30, 30, 30)", problems)
            self.assertEqual(problems.count("în afara numelui produsului"), 2)  # liniile cu „Cu BizAITEH” și „Agentul AITEH.”
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()

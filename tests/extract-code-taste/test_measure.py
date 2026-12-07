"""Tests for skills/extract-code-taste/scripts/measure.py (stdlib unittest)."""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCRIPT = ROOT / "skills/extract-code-taste/scripts/measure.py"
FIX = HERE / "fixtures"
sys.path.insert(0, str(SCRIPT.parent))
import measure  # noqa: E402


def run_script(*args, env=None):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, env=env)


class HelpParsing(unittest.TestCase):
    def test_cobra_style(self):
        text = (FIX / "fakecli").read_text().split('LIST = """')[1].split('"""')[0]
        p = measure.parse_help(text)
        self.assertEqual(p["sections"], ["Usage", "Examples", "Flags", "Global Flags"])
        self.assertEqual(p["usage"], "brisk widget list [flags]")
        flags = {f["long"]: f for f in p["flags"]}
        self.assertEqual(flags["--output"]["short"], "-o")
        self.assertEqual(flags["--output"]["value"], "string")
        self.assertIsNone(flags["--sort-by"]["short"])
        self.assertTrue(flags["--quiet"]["global"])

    def test_kubectl_style_flags_and_caps_sections(self):
        text = ("Options:\n    --dry-run='none':\n\tMust be \"none\".\n\n    -o, --output='':\n\tOutput format.\n\n"
                "USAGE\n  gh <command>\n\nCORE COMMANDS\n  auth:        Authenticate gh\n  pr:          Manage pull requests\n")
        p = measure.parse_help(text)
        self.assertIn("CORE COMMANDS", p["sections"])
        self.assertEqual([c["name"] for c in p["commands"]], ["auth", "pr"])
        out = next(f for f in p["flags"] if f["long"] == "--output")
        self.assertEqual(measure.value_style(out["value"]), "=default")
        self.assertEqual(out["desc"], "Output format.")

    def test_casing(self):
        self.assertEqual([measure.casing(x) for x in ("all-namespaces", "pull_policy", "pullPolicy", "IfNotPresent", "name")],
                         ["kebab", "snake", "camel", "pascal", "lower"])


@unittest.skipIf(os.name != "posix", "pty probes need POSIX")
class CliCrawl(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="taste-cli-"))
        env = dict(os.environ, TASTE_TEST_SECRET="hunter2")
        res = run_script("cli", FIX / "fakecli", cls.tmp / "out", env=env)
        assert res.returncode == 0, res.stderr
        cls.out = cls.tmp / "out"
        cls.digest = json.loads((cls.out / "digest.json").read_text())

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_tree_and_flags(self):
        t, f = self.digest["tree"], self.digest["flags"]
        self.assertEqual(t["commands"], 4)
        self.assertEqual(t["leaf_depth"]["max"], 2)
        self.assertEqual(f["multiword_casing"][0][0], "kebab")
        self.assertIn("--quiet", f["global"])
        self.assertTrue((self.out / "help/widget-list.txt").is_file())

    def test_errors_and_color(self):
        e = self.digest["errors"]
        self.assertEqual(e["bad-flag"]["exit"], 2)
        self.assertEqual(e["bad-flag"]["stream"], "stderr")
        self.assertEqual(e["bad-flag"]["prefix"], "error")
        self.assertTrue(e["bad-flag"]["points_to_help"])
        self.assertTrue(e["typo-command"]["did_you_mean"])
        self.assertEqual(self.digest["color"], {"help_tty": True, "help_piped": False, "help_tty_no_color": False, "error_tty": False})

    def test_sandbox_never_runs_actions_or_leaks_env(self):
        self.assertFalse((self.out / "sandbox/home/TRIPPED").exists(), "a non-help action ran")
        self.assertNotIn("root-noargs", self.digest["probes"])
        version = (self.out / "probes/version-flag.txt").read_text()
        self.assertIn("clean", version)
        self.assertIn(str((self.out / "sandbox/home").resolve()), version)

    def test_transcript_format(self):
        text = (self.out / "probes/bad-flag.txt").read_text().splitlines()
        self.assertTrue(text[0].startswith("# probe · bad-flag"))
        self.assertEqual(text[1], "$ fakecli --definitely-not-a-flag")
        self.assertEqual(text[-1], "[exit 2 · stderr]")

    def test_probe_tty_prompt_is_killed(self):
        res = run_script("probe", self.out, "hang", "--tty", "--timeout", "1", "--", sys.executable, "-c",
                         "import sys; sys.stdout.write('Delete? [y/N] '); sys.stdout.flush(); sys.stdin.readline()")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("Delete? [y/N]", res.stdout)
        self.assertIn("timed out (killed)", res.stdout)

    def test_single_action_cli_gets_help_only(self):
        script = self.tmp / "halt.sh"
        script.write_text('#!/bin/sh\ncase "$1" in --help) printf "Usage: halt [options]\\n  -h   halt the machine\\n";; '
                          '*) echo "$*" >> "$HOME/TRIPPED";; esac\n')
        script.chmod(0o755)
        res = run_script("cli", script, self.tmp / "halt")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertFalse((self.tmp / "halt/sandbox/home/TRIPPED").exists(), "sent more than --help to a single-action CLI")
        probes = json.loads((self.tmp / "halt/digest.json").read_text())["probes"]
        self.assertEqual(sorted(probes), ["root-help-tty", "root-help-tty-nocolor"])

    def test_refuses_non_help_binary(self):
        script = self.tmp / "nohelp.sh"
        script.write_text("#!/bin/sh\necho hello\n")
        script.chmod(0o755)
        res = run_script("cli", script, self.tmp / "nohelp")
        self.assertEqual(res.returncode, 2)
        self.assertIn("refusing to crawl", res.stderr)


class ConfigAndCode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="taste-repo-"))
        cls.repo = cls.tmp / "repo"
        shutil.copytree(FIX / "repo", cls.repo)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_config(self):
        res = run_script("config", self.repo, self.tmp / "config")
        self.assertEqual(res.returncode, 0, res.stderr)
        d = json.loads((self.tmp / "config/digest.json").read_text())
        self.assertEqual(d["files"]["manifests"], 3)
        self.assertEqual(d["keys"]["k8s_shape_pct"], 100)
        self.assertEqual(d["keys"]["multiword_casing"][0][0], "camel")
        self.assertEqual(d["lists"]["named_first_key_pct"], 100)
        self.assertEqual(d["lists"]["dash_flush_with_parent_pct"], 100)
        self.assertEqual(d["values"]["enum_word_casing"][0][0], "pascal")
        self.assertEqual(set(d["values"]["enum_samples"]), {"IfNotPresent", "Always"})
        self.assertEqual(d["style"]["indent_unit"], 2)
        self.assertNotIn("Sup3rS3cret", (self.tmp / "config/digest.md").read_text())
        self.assertNotIn("Sup3rS3cret", (self.tmp / "config/digest.json").read_text())
        g = d["go_api"]
        self.assertEqual(g["fields"], 9)
        self.assertEqual(g["bool_fields"], 1)
        self.assertEqual(g["string_enum_types"], 1)
        self.assertEqual(g["conditions"], 1)

    def test_symlink_outside_repo_is_ignored(self):
        outside = self.tmp / "private.md"
        outside.write_text("secret notes")
        (self.repo / "DESIGN.md").symlink_to(outside)
        try:
            self.assertNotIn("DESIGN.md", measure.repo_files(self.repo))
        finally:
            (self.repo / "DESIGN.md").unlink()

    def test_code(self):
        res = run_script("code", self.repo, self.tmp / "code")
        self.assertEqual(res.returncode, 0, res.stderr)
        g = json.loads((self.tmp / "code/digest.json").read_text())["go"]
        self.assertEqual(g["module"], "example.com/brisk")
        self.assertEqual(g["fan_in_top"][0], ["pkg/store", 1])
        self.assertEqual(g["interfaces"]["n"], 1)
        self.assertEqual(g["interfaces"]["implemented_in_same_package_pct"], 0)
        self.assertEqual(g["constructors"]["n"], 2)
        self.assertEqual(g["constructors"]["variadic_pct"], 50)
        self.assertEqual(g["errors"]["wrap_suffix_pct"], 100)
        self.assertEqual(g["context_first_pct"], 100)
        self.assertEqual(g["counts"]["sentinel errors"], 1)
        self.assertEqual(g["tests"]["table_driven"], 1)


class Check(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="taste-check-"))
        self.taste = self.tmp / "taste"
        shutil.copytree(FIX / "taste-good", self.taste)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def check(self, *extra):
        buf = io.StringIO()
        with redirect_stdout(buf), self.assertRaises(SystemExit) as cm:
            measure.main(["check", str(self.taste), *extra])
        return cm.exception.code, buf.getvalue()

    def test_good_passes(self):
        code, out = self.check("--forbid", "brisk", "--source", str(FIX / "repo"))
        self.assertEqual(code, 0, out)

    def test_bad_rules_and_pieces_fail(self):
        md = (self.taste / "TASTE.md").read_text()
        md = md.replace("         - Short flags only for -A -o -q -y, same letter everywhere [100%]\n", "")
        md = md.replace("- Grammar `<noun> <verb>` with 2 verbs (list, delete) [2/2 leaves]", "- Commands feel clean and intuitive")
        (self.taste / "TASTE.md").write_text(md)
        (self.taste / "usage/signature.txt").write_text("# Signature · x\n$ quill gadget list\nNAME\n")
        (self.taste / "config/lists.yaml").write_text("# Lists · TODO\nspec:\n\tports: []\n")
        code, out = self.check()
        self.assertEqual(code, 1)
        for needle in ("Usage: 2 rules", "rule has no number", "lacks trailing evidence", "has no `[exit N",
                       "placeholder text", "tab indentation"):
            self.assertIn(needle, out)

    def test_forbidden_name_and_verbatim_copy_fail(self):
        (self.taste / "config/application.yaml").write_text(
            "# Application · brisk thing\n"
            + "\n".join(f"  {ln}" for ln in (FIX / "repo/pkg/store/store.go").read_text().splitlines()[8:30]) + "\n")
        code, out = self.check("--forbid", "brisk", "--source", str(FIX / "repo"))
        self.assertEqual(code, 1)
        self.assertIn("forbidden source word `brisk`", out)
        self.assertIn("copied verbatim", out)

    def test_taste_inside_source_repo_is_not_a_copy_of_itself(self):
        repo = self.tmp / "repo"
        shutil.copytree(FIX / "repo", repo)
        shutil.move(str(self.taste), repo / "taste")
        self.taste = repo / "taste"
        long_lines = "\n".join(f"  note{i}: this line is long enough to count as source text" for i in range(4))
        (self.taste / "config/lists.yaml").write_text("# Lists · named items\nspec:\n" + long_lines + "\n")
        code, out = self.check("--source", str(repo))
        self.assertEqual(code, 0, out)

    def test_missing_signature_fails(self):
        (self.taste / "config/signature.yaml").unlink()
        (self.taste / "TASTE.md").write_text((self.taste / "TASTE.md").read_text().replace(
            "- [Signature · spec and status](config/signature.yaml)\n", ""))
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn("exactly one `Signature", out)


if __name__ == "__main__":
    unittest.main()

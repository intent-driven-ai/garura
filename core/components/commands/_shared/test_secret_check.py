#!/usr/bin/env python3
"""secret_check.py: what looks like a secret, and what only looks like it might.

    python3 test_secret_check.py

The keys here are made up, and put together at run time so no scanner finds one in this file.
"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import secret_check as sc  # noqa: E402

KEY = "a1B2c3D4" * 5
SECRET = [
    (".env", "A=1\n"), ("config/.env.production", ""), ("prod.env", "PORT=1\n"), (".envrc", "use nix\n"), ("infra/live.tfvars", "region = 1\n"),
    ("infra/live.auto.tfvars.json", "{}"), (".aws/credentials", "x"), ("deploy.pem", "x"), ("keys/id_rsa", "x"), ("id_ed25519", "x"),
    (".git-credentials", "x"), ("service-account.json", "{}"),
    (".npmrc", "//registry.npmjs.org/:_authToken=npm" + "_" + KEY[:36]), (".npmrc", "//host/:_auth" + "Token=0f3c2a51-77aa-4c1e-" + "b1c5-9d1f00aa11bb\n"),
    (".pypirc", "[pypi]\nusername = __token__\npassword = " + "pypi-" + KEY + "\n"),
    ("settings.py", 'DB_PASSWORD = "%s"\n' % "Tr0ub4dor&3x"), ("src/config.ts", "const stripeSecretKey = '%s'\n" % KEY),
    ("app.json", '{"clientSecret": "%s"}' % KEY), ("pay.py", 'KEY = "sk_' + 'live_' + KEY[:24] + '"\n'), ("pay.rb", 'k = "rk_' + 'live_' + KEY[:24] + '"'),
    ("maps.js", 'x("AI' + "za" + KEY[:35] + '")'), ("aws.py", 'a = "AK' + "IA" + "ABCDEFGH12345678" + '"'), ("bot.py", "t = 'github" + "_pat_" + KEY + "'"),
    ("key.txt", "-----BEGIN " + "OPENSSH PRIVATE KEY-----"), ("key.asc", "-----BEGIN PGP " + "PRIVATE KEY BLOCK-----"),
    ("docker-compose.yml", "environment:\n  - POSTGRES_PASSWORD=%s\n" % "h8Kq2mZp"), ("deploy.sh", "export API_TOKEN=%s\n" % KEY),
    ("app.properties", "db.password=%s\n" % "h8Kq2mZp"), ("values.yaml", "db:\n  password: %s\n" % "h8Kq2mZp"),
    ("Dockerfile", "ENV API_KEY=%s\n" % KEY), (".env.example", "API_KEY=%s\n" % KEY),
    ("db.py", 'URL = "postgres://app:%s@db.internal/clinic"\n' % "h8Kq2mZp"),
]
FINE = [
    (".env.example", "DB_PASSWORD=\nAPI_KEY=your-api-key\nTOKEN=<token>\nSECRET_KEY=changeme\nPORT=3000\n"), (".env.sample", "API_KEY=xxxxxxxxxxxx\n"),
    ("env.template", "API_KEY=${API_KEY}\n"), ("example.env", "DB_PASSWORD=\n"), ("terraform.tfvars.example", 'db_password = ""\n'),
    (".npmrc", "save-exact=true\n//registry/:_authToken=${NPM_TOKEN}\n"), (".pypirc", "[distutils]\nindex-servers = pypi\n"),
    ("src/login.py", 'password = os.environ["DB_PASSWORD"]\ntoken = read_token()\nPASSWORD_MIN_LENGTH = 12\n'),
    ("src/form.tsx", '<input type="password" name="password" />\nconst passwordLabel = "Choose-a-password"\n'),
    ("src/auth.py", 'TOKEN_TYPE = "authorization_code"\nAPI_KEY_HEADER = "X-Api-Key"\nsecret = "client_secret"\n'),
    ("locales/de.json", '{"password": "Passwort", "api_key": "settings.api_key"}'), ("k8s.yaml", "secretKeyRef:\n  name: db\n  key: password\npassword: string\n"),
    ("README.md", "Set DB_PASSWORD=<your password> and run. The token is in the vault.\n"), ("db.py", 'URL = "postgres://user:password@localhost/test"\n'),
    ("style.css", ".sk-folding-cube-container-wide-x { }\n"), ("id_rsa.pub", "ssh-rsa AAAA"), ("docs/monkey.md", "x"), ("src/environment.ts", "x"),
    ("tests/test_login.py", 'login(password="wrong")\n'),
]


class Secrets(unittest.TestCase):
    def test_what_looks_like_a_secret_is_found(self):
        for path, text in SECRET:
            self.assertTrue(sc.why(path, text), (path, text[:30]))

    def test_names_examples_and_readers_of_a_secret_are_no_alarm(self):
        for path, text in FINE:
            self.assertIsNone(sc.why(path, text), (path, text[:60]))

    def test_a_sentence_that_gives_a_password_away_and_one_that_only_speaks_of_it(self):
        value = "Sup3r" + "SecretPass99"
        for text in ("log in with password=%s." % value, "db_password: %s, as before" % value, "`API_KEY=%s`" % value, 'the "secret": "%s"' % value):
            self.assertTrue(sc.in_words(text), text)
        for text in ("the password must have 12 characters", "password: required", "token=<token>", "reset_password=true", "set PASSWORD=changeme first"):
            self.assertFalse(sc.in_words(text), text)

    def test_what_the_last_commit_holds_already_is_no_new_alarm(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)

        def put(text):
            with open(os.path.join(root, "helper.py"), "w") as fh:
                fh.write(text)
        old = 'DEMO_PASSWORD = "%s"\n' % KEY
        put(old)
        for args in (["init", "-q"], ["add", "."], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "x"]):
            subprocess.run(["git", "-C", root] + args, check=True)
        put(old + "x = 1\n")
        self.assertEqual(sc.found(root, ["helper.py"]), [])
        put(old + 'API_KEY = "%s"\n' % KEY[::-1])
        self.assertEqual([h["file"] for h in sc.found(root, ["helper.py"])], ["helper.py"])

    def test_the_command_names_the_file_and_never_what_is_in_it(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        for name, text in (("a.py", 'DB_PASSWORD = "%s"\n' % KEY), ("b.py", "x = 1\n")):
            with open(os.path.join(root, name), "w") as fh:
                fh.write(text)

        def run(*files):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                return sc.main(["--repo", root, "--files"] + list(files)), out.getvalue()
        code, said = run("b.py", "a.py")
        self.assertEqual(code, 1)
        self.assertIn("a.py", json.loads(said)["plain"])
        self.assertNotIn(KEY[:8], said)
        self.assertEqual(run("b.py", ".env")[0], 0)  # a deleted file leaves nothing behind to find


if __name__ == "__main__":
    unittest.main()

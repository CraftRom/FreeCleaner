import ast
from pathlib import Path

ROOT = Path(__file__).parents[1]


def test_single_close_event_and_real_toggle_animation():
    source = (ROOT / "freecleaner" / "qt_app.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    app_class = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "FreeCleanerQt")
    close_events = [node for node in app_class.body if isinstance(node, ast.FunctionDef) and node.name == "closeEvent"]
    assert len(close_events) == 1
    assert "QPropertyAnimation(self, b\"position\"" in source
    assert "QThread.terminate" not in source


def test_installer_no_longer_edits_main_config_with_string_surgery():
    source = (ROOT / "installer.iss").read_text(encoding="utf-8")
    assert "ReplaceOrAddJsonLanguage" not in source
    assert "DefaultLanguage" in source
    assert "installer-language.json" not in source
    assert "runasoriginaluser" in source
    assert "uninsdeletevalue uninsdeletekeyifempty" in source
    assert "ReadInstalledInfoFromRoot(HKCU)" not in source
    assert "MinVersion=10.0" in source

def test_runtime_dependencies_do_not_reintroduce_unused_pillow():
    requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    requirement_lines = [
        line.strip().lower()
        for line in requirements.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    assert not any(line.startswith("pillow") for line in requirement_lines)


def test_release_workflow_publishes_pinned_self_signed_releases():
    workflow = (ROOT / ".github" / "workflows" / "build-release-notify.yml").read_text(encoding="utf-8")
    assert "WINDOWS_SIGNING_CERTIFICATE_BASE64 secret is required" in workflow
    assert "Cert:\\CurrentUser\\Root" in workflow
    assert "Cert:\\CurrentUser\\TrustedPublisher" in workflow
    assert "SIGNING_CERT_SHA256" in workflow
    assert "freecleaner/build_trust.py" in workflow
    assert "name: Create Release & Upload Assets" in workflow
    assert "UNSIGNED TEST BUILD" not in workflow
    assert "signing_available" not in workflow
    assert "self-signed" in workflow.lower()
    assert "Get-PfxData" in workflow
    assert "-CodeSigningCert" in workflow
    assert "Required EKU: 1.3.6.1.5.5.7.3.3" in workflow
    assert "exportable code-signing certificate with a private key" not in workflow


def test_self_signed_generator_reimports_and_validates_pfx():
    wrapper = (ROOT / "scripts" / "create_self_signed_release_certificate.bat").read_text(encoding="utf-8")
    generator = (ROOT / "scripts" / "create_self_signed_release_certificate.ps1").read_text(encoding="utf-8")
    assert "create_self_signed_release_certificate.ps1" in wrapper
    assert "Remove-CertificateIfPresent -Thumbprint $createdThumbprint" in generator
    assert "Import-PfxCertificate" in generator
    assert "-CodeSigningCert" in generator
    assert "1.3.6.1.5.5.7.3.3" in generator
    assert "HasPrivateKey" in generator

"""Arayüz dosyalarının statik kontrolleri (CLAUDE Yapma, DESIGN Başarı ölçütleri)."""

import re
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

WEB = Path(__file__).resolve().parent.parent / "web"
client = TestClient(app)


def test_ui_files_and_fonts_are_served():
    for path in ("app.js", "vendor/fonts/InterVariable.woff2", "vendor/fonts/JetBrainsMono-Regular.woff2"):
        assert client.get(f"/static/{path}").status_code == 200, path
    page = client.get("/").text
    assert "/static/app.js" in page and "/static/vendor/chart.umd.min.js" in page


def test_no_inline_styles():
    """Inline stil yazılmaz; durumlar sınıf ve data-* öznitelikleriyle yönetilir."""
    assert "style=" not in (WEB / "index.html").read_text(encoding="utf-8")
    js = (WEB / "app.js").read_text(encoding="utf-8")
    assert "style=" not in js and ".style." not in js


def test_css_uses_only_design_tokens():
    """Renkler yalnızca :root token bloğunda tanımlanır; geri kalanı var(--...) kullanır."""
    css = (WEB / "styles.css").read_text(encoding="utf-8")
    root, rest = css.split("}", 1)
    tokens = set(re.findall(r"#[0-9A-Fa-f]{6}", root))
    design = set(re.findall(r'"(#[0-9A-Fa-f]{6})"', (WEB.parent / "DESIGN.md").read_text(encoding="utf-8")))
    assert tokens and tokens <= design
    assert not re.findall(r"#[0-9A-Fa-f]{3,8}\b|rgba?\(|hsla?\(", rest)


def test_no_judgemental_words_in_ui():
    text = " ".join((WEB / name).read_text(encoding="utf-8").lower() for name in ("index.html", "app.js"))
    for word in ("bağımlı", "hastalık", "teşhis"):
        assert word not in text

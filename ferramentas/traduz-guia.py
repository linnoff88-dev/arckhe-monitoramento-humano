#!/usr/bin/env python3
"""guia/index.html (PT) -> guia/en/ e guia/es/ pelo tradutor central arckhe-traduz (assinatura).
Traduz só o <title>/<meta> e o corpo (<body> até </footer>); CSS e JS ficam iguais. Uso: ferramentas/traduz-guia.py [en] [es]"""
import re, subprocess, sys
from pathlib import Path
G = Path(__file__).resolve().parent.parent / "guia"
pt = (G / "index.html").read_text()
NOME = {"en": ("inglês", "Human Flow Monitor"), "es": ("espanhol da América Latina", "Monitoreo humano")}
T = {"en": '{"temaClaro": "Light theme", "temaEscuro": "Dark theme", "copiado": "Copied", "avisoCopiado": "Prompt copied.", "selecione": "Select the text and copy", "pausar": "Pause", "repetir": "Replay"}',
     "es": '{"temaClaro": "Tema claro", "temaEscuro": "Tema oscuro", "copiado": "Copiado", "avisoCopiado": "Instrucción copiada.", "selecione": "Selecciona el texto y copia", "pausar": "Pausar", "repetir": "Repetir"}'}
def tr(txt, l):
    lingua, nome = NOME[l]
    pedido = (f"Traduza o HTML abaixo para {lingua}. Devolva SÓ o HTML, sem cerca de código, com exatamente as mesmas tags, "
              f"atributos, classes, ids, URLs e números. Traduza texto visível, alt, aria-label e o pedido para a IA dentro do <pre>. "
              f"O nome do projeto 'Monitoramento humano' vira '{nome}'. Mantenha 'ARCKHÉ AI', 'PRO', 'arckhe', 'Claude Code', 'Codex', 'OpenCV', 'LGPD'. "
              f"Use ponto decimal no inglês (3.6 s). Tom simples, para leigo.\n\n{txt}")
    r = subprocess.run(["arckhe-traduz"], input=pedido, capture_output=True, text=True, timeout=1500)
    out = r.stdout.strip()
    out = re.sub(r"^```html?\n|\n```$", "", out)
    if len(out) < len(txt) * 0.6:
        sys.exit(f"tradução {l} curta demais: {r.stderr[-400:]}")
    return out
for l in sys.argv[1:] or ["en", "es"]:
    a = pt.index("<title>"); b = pt.index('<link rel="alternate"')
    c = pt.index("<body>"); d = pt.index("</footer>") + len("</footer>")
    head = tr(pt[a:b], l); corpo = tr(pt[c:d], l)
    h = pt[:a] + head + "\n" + pt[b:c] + corpo + pt[d:]
    h = h.replace('<html lang="pt-BR">', f'<html lang="{l}">')
    h = re.sub(r'src="assets/', 'src="../assets/', h)
    h = re.sub(r'src="\.\./assets/(banner(?:-grade)?)\.jpg"', rf'src="../assets/\1-{l}.jpg"', h)
    h = re.sub(r'<span class="lang"[^>]*>.*?</span>(?=\n</div></div>)',
               ('<span class="lang" aria-label="Language"><a href="../">PT</a><a class="on" aria-current="true" href="./">EN</a><a href="../es/">ES</a></span>' if l == "en" else
                '<span class="lang" aria-label="Idioma"><a href="../">PT</a><a href="../en/">EN</a><a class="on" aria-current="true" href="./">ES</a></span>'), h, flags=re.S)
    h = re.sub(r"^var T=\{.*?\};", "var T=" + T[l] + ";", h, flags=re.M)
    h = h.replace('content="https://linnoff88-dev.github.io/arckhe-monitoramento-humano/guia/assets/banner.jpg"', f'content="https://linnoff88-dev.github.io/arckhe-monitoramento-humano/guia/assets/banner-{l}.jpg"')
    (G / l / "index.html").write_text(h)
    print(l, "ok", len(h))

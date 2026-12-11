"""Adiciona ao SVG da cobrinha um título com o total de dias com contribuições."""

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import xml.etree.ElementTree as ET


def preservar(caminho):
    arvore = ET.parse(caminho)
    raiz = arvore.getroot()
    ns = "http://www.w3.org/2000/svg"
    celulas = [
        elemento for elemento in raiz.iter(f"{{{ns}}}rect")
        if "c" in elemento.get("class", "").split()
    ]
    if not celulas:
        raise ValueError(f"{caminho}: o SVG não contém um calendário válido")

    # A animação original do snk fica intacta: a cobra come os dias e o
    # calendário volta inteiro a cada volta do loop.
    ativos = sum(len(celula.get("class").split()) > 1 for celula in celulas)
    agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
    titulo = ET.Element(f"{{{ns}}}title")
    titulo.text = (
        f"Calendário do GitHub: {ativos} dias com contribuições nos últimos 12 meses. "
        + agora.strftime("Atualizado em %d/%m/%Y às %H:%M (Brasília).")
    )
    raiz.insert(0, titulo)
    if caminho.stem.endswith("-dark"):
        # Mesmo painel do resto do perfil (scripts/gen_svgs.py): o README usa só esta versão, nos dois temas.
        x, y, w, h = (float(v) for v in raiz.get("viewBox").split())
        c = 14
        contorno = f"M{x + c + 1} {y + 1} H{x + w - 1} V{y + h - c - 1} L{x + w - c - 1} {y + h - 1} H{x + 1} V{y + c + 1} Z"
        cantos = (f"M{x + 1} {y + c + 19} V{y + c + 1} L{x + c + 1} {y + 1} H{x + c + 19} "
                  f"M{x + w - 1} {y + h - c - 19} V{y + h - c - 1} L{x + w - c - 1} {y + h - 1} H{x + w - c - 19}")
        raiz.insert(1, ET.Element(f"{{{ns}}}path", {"d": contorno, "fill": "#020604", "stroke": "#00ff41", "stroke-opacity": ".35"}))
        raiz.insert(2, ET.Element(f"{{{ns}}}path", {"d": cantos, "fill": "none", "stroke": "#00ff41", "stroke-width": "2"}))
    ET.register_namespace("", ns)
    # O gerador roda em Docker e cria arquivos de outro usuário. A pasta dist
    # pertence ao runner: substituímos o arquivo sem alterar suas permissões.
    temporario = caminho.with_suffix(".tmp")
    arvore.write(temporario, encoding="utf-8", xml_declaration=True)
    temporario.replace(caminho)
    print(f"{caminho}: {ativos} dias ativos; animação da cobrinha intacta")


if __name__ == "__main__":
    for caminho in (Path("dist/snake-light.svg"), Path("dist/snake-dark.svg")):
        preservar(caminho)

"""Publica um cartão de atividade com horário de atualização, sem cache de 24h no perfil."""

from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo
import os
import xml.etree.ElementTree as ET


def main():
    agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
    parametros = {
        "user": os.environ.get("GITHUB_REPOSITORY_OWNER", "TheDougg"),
        "hide_border": "true",
        "background": "00000000",
        "ring": "00ff41",
        "fire": "00ff41",
        "currStreakLabel": "00ff41",
        "sideLabels": "6fbf7f",
        "currStreakNum": "d7ffe0",
        "sideNums": "d7ffe0",
        "dates": "6fbf7f",
        "stroke": "1f5c2e",
        "locale": "pt_BR",
        # Uma URL nova em cada execução evita reutilizar uma resposta antiga.
        "v": str(int(agora.timestamp())),
    }
    pedido = Request(
        "https://streak-stats.demolab.com?" + urlencode(parametros),
        headers={"User-Agent": "github-profile-activity", "Cache-Control": "no-cache"},
    )
    with urlopen(pedido, timeout=45) as resposta:
        svg = ET.fromstring(resposta.read())

    ns = "http://www.w3.org/2000/svg"
    textos = {" ".join(elemento.itertext()).strip() for elemento in svg.iter(f"{{{ns}}}text")}
    if svg.tag != f"{{{ns}}}svg" or not {
        "Total de Contribuições", "Sequência Atual", "Maior Sequência"
    }.issubset(textos):
        raise ValueError("O serviço não retornou um cartão de atividade válido; mantendo a versão publicada.")

    ET.register_namespace("", ns)
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    svg.set("viewBox", "0 0 495 220")
    svg.set("height", "220px")
    # Mesmo painel do resto do perfil (scripts/gen_svgs.py): fundo preto, dois cantos chanfrados, linha neon.
    # Fica escuro nos dois temas do GitHub, por isso o texto pode ser claro.
    contorno = "M15 1 H494 V205 L480 219 H1 V15 Z"
    svg.insert(0, ET.Element(f"{{{ns}}}path", {"d": contorno, "fill": "#020604", "stroke": "#00ff41", "stroke-opacity": ".35"}))
    svg.insert(1, ET.Element(f"{{{ns}}}path", {
        "d": "M1 33 V15 L15 1 H33 M494 187 V205 L480 219 H462", "fill": "none", "stroke": "#00ff41", "stroke-width": "2",
    }))
    rodape = ET.SubElement(svg, f"{{{ns}}}text", {
        "x": "247.5", "y": "208", "text-anchor": "middle", "fill": "#6fbf7f",
        "font-family": "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace", "font-size": "10.5",
    })
    rodape.text = "Atualizado em " + agora.strftime("%d/%m/%Y às %H:%M") + " · Brasília"
    destino = Path("dist/atividade.svg")
    destino.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(svg).write(destino, encoding="utf-8", xml_declaration=True)
    print(rodape.text)


if __name__ == "__main__":
    main()

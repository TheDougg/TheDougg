"""Atualiza data/numeros.json: PRs que abri e revisões que fiz em PRs de outras pessoas.

Rode na sua máquina, com o gh logado:
    python scripts/numeros.py && python scripts/gen_svgs.py

Não roda no CI de propósito. A maior parte do trabalho está em repositórios privados, e contar
isso num workflow exigiria guardar neste repositório público um token com leitura de todos eles.
O painel mostra o piso da dezena ("150+"), então o número só fica desatualizado para menos.
"""
import json
import subprocess
from datetime import date
from pathlib import Path

DESTINO = Path(__file__).resolve().parent.parent / "data" / "numeros.json"


def contar(busca):
    saida = subprocess.run(
        ["gh", "api", "-X", "GET", "search/issues", "-f", f"q={busca}", "-f", "per_page=1", "--jq", ".total_count"],
        capture_output=True, text=True, check=True,
    ).stdout
    return int(saida.strip())


def main():
    numeros = {
        "prs": contar("type:pr author:@me"),
        "revisoes": contar("type:pr reviewed-by:@me -author:@me"),
        "medido_em": date.today().isoformat(),
    }
    DESTINO.write_text(json.dumps(numeros, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(numeros)


if __name__ == "__main__":
    main()

// Worker da Cloudflare: jogada do jogo da velha com um clique + contador de visitas.
//   GET /jogar?casa=5   → grava a jogada (e a resposta do bot) num commit e volta pro perfil
//   GET /visitas.svg    → badge do contador (sem cache, para o GitHub buscar a cada visita)
// Segredo: GITHUB_TOKEN (fine-grained, só Contents read/write em TheDougg/TheDougg). KV: VISITAS.
// Freios (wrangler.toml): FREIO_IP e FREIO_GERAL, bindings de rate limit da Cloudflare.
//
// /jogar é um GET que escreve no repositório, então só vale o clique de uma pessoa no perfil:
//   1. casa válida (1 a 9), conferida antes de qualquer chamada ao GitHub;
//   2. navegação de verdade vinda do github.com (cabeçalhos Sec-Fetch-* e Referer, que só o navegador escreve);
//   3. limite por IP e limite geral de jogadas por minuto;
//   4. reserva da cota da API: o jogo pausa antes de gastar a cota que a conta usa no resto do dia.
import { atualizarReadme, jogar, novoEstado, REPO } from "../../velha/jogo.mjs";

const PERFIL = `https://github.com/${REPO.split("/")[0]}`;
const VOLTA = `${PERFIL}#-jogue-comigo-jogo-da-velha-contra-meu-bot`;
const ROBOS = /bot|crawl|spider|slurp|preview|fetch|curl|wget|python|httpclient/i;
const ESPERA_MS = 3000; // intervalo mínimo entre jogadas do mesmo IP (por instância)
const RESERVA_DA_COTA = 2000; // das 5.000 chamadas/hora da conta, o jogo nunca desce abaixo disto
const ultimaJogada = new Map();
let pausadoAte = 0;

export default {
  // O cron do GitHub Actions é descartado sob carga (chegava a rodar 1x por dia).
  // O da Cloudflare é pontual: dispara a cobrinha de hora em hora via repository_dispatch.
  async scheduled(_evento, env) {
    const r = await fetch(`https://api.github.com/repos/${REPO}/dispatches`, {
      method: "POST",
      headers: cabecalhos(env.GITHUB_TOKEN),
      body: JSON.stringify({ event_type: "atualizar-perfil" }),
    });
    if (!r.ok) throw new Error(`dispatch: ${r.status} ${await r.text()}`);
  },

  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === "/jogar") {
      // qualquer falha (token ausente, GitHub fora) só devolve o visitante pro perfil
      return jogada(req, env, url).catch((e) => (console.error(e), Response.redirect(VOLTA, 302)));
    }
    if (url.pathname === "/visitas.svg") return visitas(env);
    if (url.pathname === "/robots.txt") return new Response("User-agent: *\nDisallow: /\n");
    return Response.redirect(PERFIL, 302);
  },
};

/** Só o navegador escreve Sec-Fetch-*: uma <img>, um iframe ou um script em outro site não passam por aqui. */
function cliqueNoPerfil(req) {
  const h = req.headers;
  if (req.method !== "GET" || h.get("sec-fetch-dest") !== "document" || h.get("sec-fetch-mode") !== "navigate") return false;
  // "none" = link aberto direto pela pessoa (app do GitHub no celular, barra de endereço)
  if (h.get("sec-fetch-site") === "none") return true;
  try {
    return new URL(h.get("referer") ?? "").origin === "https://github.com";
  } catch {
    return false;
  }
}

async function dentroDoLimite(env, ip) {
  const agora = Date.now();
  if (agora - (ultimaJogada.get(ip) ?? 0) < ESPERA_MS) return false;
  if (ultimaJogada.size > 2000) ultimaJogada.clear();
  ultimaJogada.set(ip, agora);
  // Contadores da Cloudflare: valem entre instâncias. O geral segura um ataque distribuído em muitos IPs.
  if (env.FREIO_IP && !(await env.FREIO_IP.limit({ key: ip })).success) return false;
  if (env.FREIO_GERAL && !(await env.FREIO_GERAL.limit({ key: "todas-as-jogadas" })).success) return false;
  return true;
}

async function jogada(req, env, url) {
  const volta = Response.redirect(VOLTA, 302);
  const casa = Number(url.searchParams.get("casa"));
  if (!Number.isInteger(casa) || casa < 1 || casa > 9) return volta;
  if (ROBOS.test(req.headers.get("user-agent") ?? "") || !cliqueNoPerfil(req)) return volta;
  if (Date.now() < pausadoAte) return volta;
  if (!(await dentroDoLimite(env, req.headers.get("cf-connecting-ip") ?? "?"))) return volta;

  const gh = github(env.GITHUB_TOKEN);
  for (let tentativa = 0; tentativa < 4; tentativa++) {
    const ref = await gh(`git/ref/heads/main`);
    if (Date.now() < pausadoAte) break; // a cota entrou na reserva: para antes de gastar mais
    const base = await gh(`git/commits/${ref.object.sha}`);
    const [estadoArq, readmeArq] = await Promise.all([
      gh(`contents/data/velha.json?ref=${ref.object.sha}`).catch(() => null),
      gh(`contents/README.md?ref=${ref.object.sha}`),
    ]);
    const estado = estadoArq ? JSON.parse(base64(estadoArq.content)) : novoEstado();
    const { mudou } = jogar(estado, casa, null);
    if (!mudou) break;

    const arvore = await gh("git/trees", "POST", {
      base_tree: base.tree.sha,
      tree: [
        { path: "data/velha.json", mode: "100644", type: "blob", content: JSON.stringify(estado, null, 2) + "\n" },
        { path: "README.md", mode: "100644", type: "blob", content: atualizarReadme(base64(readmeArq.content), estado) },
      ],
    });
    // autor fictício (.invalid) para as jogadas dos visitantes não contarem como contribuição sua
    const commit = await gh("git/commits", "POST", {
      message: `velha: jogada anônima na casa ${casa}`,
      tree: arvore.sha,
      parents: [ref.object.sha],
      author: { name: "bot da velha", email: "bot@velha.invalid" },
    });
    try {
      await gh("git/refs/heads/main", "PATCH", { sha: commit.sha });
      break;
    } catch (e) {
      if (e.status !== 422) throw e; // 422 = alguém commitou antes: refaz em cima do novo main
    }
  }
  return volta;
}

function cabecalhos(token) {
  return {
    authorization: `Bearer ${token}`,
    accept: "application/vnd.github+json",
    "user-agent": "velha-doug-worker",
    "x-github-api-version": "2022-11-28",
  };
}

function github(token) {
  return async (caminho, method = "GET", corpo) => {
    const r = await fetch(`https://api.github.com/repos/${REPO}/${caminho}`, {
      method,
      headers: cabecalhos(token),
      body: corpo ? JSON.stringify(corpo) : undefined,
    });
    // A cota é da conta inteira (gh, outros tokens). Abaixo da reserva, o jogo espera a cota renovar.
    const restante = r.headers.get("x-ratelimit-remaining");
    if (restante !== null && Number(restante) < RESERVA_DA_COTA) {
      pausadoAte = Number(r.headers.get("x-ratelimit-reset") ?? 0) * 1000 || Date.now() + 15 * 60 * 1000;
    }
    if (!r.ok) throw Object.assign(new Error(`${method} ${caminho}: ${r.status}`), { status: r.status });
    return r.json();
  };
}

function base64(conteudo) {
  const bytes = Uint8Array.from(atob(conteudo.replace(/\n/g, "")), (c) => c.charCodeAt(0));
  return new TextDecoder().decode(bytes);
}

async function visitas(env) {
  const total = Number((await env.VISITAS.get("total")) ?? 0) + 1;
  // plano grátis: 1.000 gravações/dia no KV; passou disso, mostra o número sem contar
  await env.VISITAS.put("total", String(total)).catch(() => {});
  const n = total.toLocaleString("pt-BR");
  const largura = 92 + n.length * 10;
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${largura}" height="28" role="img" aria-label="visitas: ${n}">
<rect width="${largura}" height="28" rx="4" fill="#0d1117"/><rect x="${largura - 18 - n.length * 10}" width="${18 + n.length * 10}" height="28" rx="4" fill="#00c853"/>
<rect x="${largura - 18 - n.length * 10}" width="6" height="28" fill="#00c853"/>
<rect x=".5" y=".5" width="${largura - 1}" height="27" rx="4" fill="none" stroke="#00ff41" stroke-opacity=".35"/>
<g font-family="Verdana,DejaVu Sans,sans-serif" font-size="11" font-weight="700" letter-spacing="1.2">
<text x="12" y="18" fill="#00ff41">VISITAS</text><text x="${largura - 9 - n.length * 5}" y="18" fill="#02130a" text-anchor="middle">${n}</text></g></svg>`;
  return new Response(svg, {
    headers: {
      "content-type": "image/svg+xml; charset=utf-8",
      "cache-control": "max-age=0, no-cache, no-store, must-revalidate",
      expires: "0",
    },
  });
}

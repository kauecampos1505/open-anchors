<p align="center">
  <img src="assets/logo.png" alt="Logo do Open-Anchors" width="180" />
</p>

<h1 align="center">Open-Anchors</h1>

<p align="center">
  <strong>A nuvem de AR aberta.</strong> Um Visual Positioning System (VPS)
  auto-hospedado e uma nuvem de âncoras AR persistentes e compartilhadas —
  gratuito e open source.
</p>

<p align="center">
  <a href="https://github.com/kauecampos1505/open-anchors/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/kauecampos1505/open-anchors/actions/workflows/ci.yml/badge.svg" /></a>
  <a href="LICENSE"><img alt="Licença: MIT" src="https://img.shields.io/badge/Licen%C3%A7a-MIT-teal.svg" /></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-blue.svg" />
  <img alt="GeoPose" src="https://img.shields.io/badge/GeoPose-OGC%201.0-teal.svg" />
</p>

<p align="center">
  <a href="#início-rápido">Início rápido</a> ·
  <a href="docs/ARCHITECTURE.md">Arquitetura</a> ·
  <a href="CONTRIBUTING.md">Como contribuir</a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>

> **English version:** [README.md](README.md)

## O problema

Para fixar conteúdo AR num lugar físico — uma placa numa praça, um objeto
3D num museu, um tour guiado — de forma que apareça igual para todo
mundo, hoje o desenvolvedor depende de uma nuvem proprietária: Niantic
Spatial, Google ARCore Geospatial API, Azure Spatial Anchors
(descontinuado), 8th Wall (encerrando). Esses serviços custam ~US$ 99–700+
por mês por projeto, prendem seus dados e podem sumir — cinco plataformas
grandes fecharam em menos de dois anos.

**O Open-Anchors é a alternativa aberta:** um servidor que você roda, que
guarda âncoras AR persistentes como GeoPoses OGC, serve por API REST e
sincroniza ao vivo para todos os usuários conectados. Sem conta, sem taxa
por usuário, sem fornecedor que possa desligar o serviço.

## Status

| Recurso | Estado |
| --- | --- |
| CRUD de âncoras (REST, GeoPose OGC) | ✅ Funcionando |
| Busca por proximidade (`/anchors/nearby`) | ✅ Funcionando |
| Upload de scans (fotos / nuvens de pontos) | ✅ Funcionando (metadados + armazenamento) |
| Dashboard web (mapa + CRUD + sync ao vivo) | ✅ Funcionando |
| Demo WebXR (mínima) | ✅ Funcionando |
| SDK Unity (cliente C#) | ✅ Funcionando |
| Sincronização multiusuário (WebSocket) | ✅ Funcionando (2–10 usuários) |
| Localização visual a partir de foto (`/localize`) | ⚠️ Opcional — precisa de um backend OpenVPS/HLOC |
| Construir um mapa VPS a partir de scans | 🗺️ Roadmap — precisa da integração HLOC |
| Sync WebSocket nativo no SDK Unity | 🗺️ Roadmap |
| Colaboração offline-first / CRDT | 🗺️ Roadmap |

## Início rápido

```bash
git clone https://github.com/kauecampos1505/open-anchors.git
cd open-anchors

# Opção A — Docker (um comando)
docker compose up --build
# Dashboard: http://localhost:8000  ·  Docs da API: http://localhost:8000/docs

# Opção B — Python local
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
python -m uvicorn openanchors.main:app --app-dir backend --reload
```

Criar a primeira âncora:

```bash
curl -X POST http://localhost:8000/api/v1/anchors \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "Praça da Sé — placa",
    "position": {"lat": -23.5505, "lon": -46.6333, "h": 760},
    "angles": {"yaw": 90, "pitch": 0, "roll": 0},
    "content_type": "text",
    "content": "Bem-vindo à Praça da Sé"
  }'
```

Buscar âncoras perto de um ponto:

```bash
curl 'http://localhost:8000/api/v1/anchors/nearby?lat=-23.5505&lon=-46.6333&radius_m=500'
```

## Como funciona

Uma **âncora é um GeoPose OGC** (OGC 21-056): uma posição WGS-84
(latitude, longitude, altura) mais uma orientação (quaternion unitário
ou yaw/pitch/roll). O servidor guarda as âncoras, serve por REST e
transmite as mudanças por WebSocket, para que todos no mesmo lugar vejam
as mesmas âncoras em tempo real.

A documentação completa de arquitetura está em
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) (em inglês).

## Localização visual (opcional, com honestidade)

O endpoint `POST /api/v1/localize` transforma uma foto num GeoPose —
mas só se você rodar um backend de localização visual (OpenVPS/HLOC) e
apontar o servidor para ele (`OPENANCHORS_HLOC_ENDPOINT`). Sem backend,
o endpoint responde **HTTP 501** com uma explicação, em vez de fingir
que localizou. O CRUD de âncoras, a busca por proximidade e a
sincronização multiusuário funcionam totalmente sem ele.

## Clientes

- **Dashboard web** — servido em `/`: mapa Leaflet, CRUD de âncoras,
  upload de scans, formulário de localização, atualizações ao vivo.
- **Demo WebXR** — servida em `/webxr`: verificação mínima de sessão
  `immersive-ar` + âncoras próximas.
- **SDK Unity** — [`sdk/unity/`](sdk/unity/): cliente C#, tipos GeoPose
  e conversão para coordenadas do Unity. Sem pacotes externos.

## Licença

MIT — veja [LICENSE](LICENSE).

---

**Autor:** Kauê Cerqueira Martins Campos — [kauecampos1505](https://github.com/kauecampos1505)

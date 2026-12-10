# Kuroki Tours — Behance case study

Case study de nove pranchas para publicar no Behance, no ritmo editorial dos projetos de referência (capa, briefing, identidade, desktop, atlas, rotas, mobile, sistema e fechamento). As pranchas são imagens autossuficientes: cada uma já tem título, texto e legendas. O texto de publicação fica em `COPY-DECK.md`.

## O que está aqui

| Arquivo / pasta | Uso |
| --- | --- |
| `index.html` | Fonte das nove pranchas (1400 px), usada para gerar os JPGs |
| `exports/01-cover.jpg` … `09-closing.jpg` | Arquivos para subir no Behance, nesta ordem |
| `preview.html` | Galeria local para revisar as nove pranchas |
| `contact-sheet.jpg` | Visão geral das nove pranchas em uma imagem |
| `Kuroki_Tours_Behance.pdf` | PDF de revisão com as nove páginas |
| `COPY-DECK.md` | Título, descrição, tags, alt text, legendas e resumo em português |
| `LEIA-ME.txt` | Instruções curtas para o pacote ZIP |
| `assets/` | Fontes, molduras, fotos e textura usadas na composição |
| `tools/export-behance.mjs` | Exportador Playwright que gera os JPGs a 2× (2800 px) |
| `tools/build_pdf.py` | Gera o PDF de revisão a partir dos JPGs |
| `tools/build_contact_sheet.py` | Gera a folha de contato em três colunas |

## Dimensões

| # | Arquivo | Prancha | Dimensão |
| --- | --- | --- | --- |
| 01 | `01-cover.jpg` | Capa | 2800 × 3560 |
| 02 | `02-brief.jpg` | Briefing | 2800 × 3200 |
| 03 | `03-identity.jpg` | Identidade | 2800 × 4000 |
| 04 | `04-desktop.jpg` | Home page | 2800 × 4040 |
| 05 | `05-atlas.jpg` | Atlas | 2800 × 4500 |
| 06 | `06-routes.jpg` | Rotas e estações | 2800 × 4080 |
| 07 | `07-mobile.jpg` | Mobile | 2800 × 4440 |
| 08 | `08-system.jpg` | Sistema | 2800 × 4200 |
| 09 | `09-closing.jpg` | Fechamento | 2800 × 3200 |

Todas são JPEG, qualidade 95, 2800 px de largura (2× da largura de desenho de 1400 px). O Behance aceita esta largura e mostra a versão de 1400 px na página; o arquivo maior mantém a nitidez em telas retina e no zoom.

## Como revisar

Abra `preview.html` no navegador. Se as fontes locais não carregarem por causa do `file://`, sirva a pasta:

```powershell
python -m http.server 8000 --directory behance
```

Depois abra <http://localhost:8000/preview.html>. A galeria mostra as nove pranchas, dimensões e links para os JPGs.

## Como publicar no Behance

1. Abra o Behance → **Share Work** → **Project**.
2. Título: **Kuroki Tours — Digital Field Guides for Japan**.
3. Categoria: **Web Design**.
4. Suba os nove JPGs na ordem numérica. O `01-cover.jpg` vira a capa; ajuste o crop para não cortar o título.
5. Cole a descrição da seção 2 de `COPY-DECK.md`.
6. Adicione as tags e as ferramentas (sugestão: Figma, HTML, CSS, JavaScript).
7. Troque `[Your name]` na linha de créditos.
8. Confira o aviso de projeto conceitual e os créditos de fotografia antes de publicar.

As pranchas já têm o copy, então as legendas por imagem são opcionais. Se o Behance pedir alt text, use a seção 4 do copy deck.

## Como as imagens foram geradas

- `index.html` monta as nove pranchas em 1400 px, com Fraunces, Plus Jakarta Sans e IBM Plex Mono locais, as mesmas molduras de dispositivo do conjunto de mockups e a textura de grão.
- `tools/export-behance.mjs` sobe um servidor estático local, abre a página no Chromium via Playwright, espera as fontes e as imagens e captura cada `.board` em 2× (2800 px) como JPEG q95.
- As molduras em `assets/frames/` são as capturas retina do site: desktop 2880 × 2144, tablet 1834 × 2390 e mobile 1252 × 2614.
- Para regerar, na raiz do repositório:

```powershell
cd tools
node export-behance.mjs
cd ..\behance
python tools\build_pdf.py
python tools\build_contact_sheet.py
```

- O `export-behance.mjs` fica em `tools/` na raiz do repositório; os dois scripts Python ficam em `behance/tools/`. Depois de regerar os JPGs, refaça o PDF e a folha de contato para manter os artefatos de revisão sincronizados.

## Notas do projeto

- **Kuroki Tours é um projeto conceitual**, não uma agência real nem um serviço de reservas. O próprio site informa isso no rodapé; o case study repete a nota no fechamento e na descrição.
- O site público é estático e continua em `gh-pages`; esta pasta não altera o deploy.
- A homepage, o atlas, as rotas, o mobile e o admin foram capturados do site ao vivo e compostos nas molduras. O admin abre pelo ícone de conta no cabeçalho do site (conta de demonstração: `studio` / `kuroki`).
- Números usados no case study: 09 regiões, 209 lugares mapeados, 69 guias de campo e 137 páginas HTML. O admin lista 133 páginas públicas no registro.
- Créditos de fotografia: Unsplash e Wikimedia Commons, com a página de créditos do site.
- O placeholder `[Your name]` precisa ser trocado antes de publicar.

## Referências de estrutura

- [Travel Agency Website — Victor Brilliant](https://www.behance.net/gallery/256098195/Travel-Agency-Website)
- [TYSHA — Architecture Brand Identity & Website — Victor Brilliant](https://www.behance.net/gallery/257936049/TYSHA-Architecture-Brand-Identity-Website)

A estrutura foi usada como referência de ritmo e sequência; o conteúdo, a identidade e as imagens são do Kuroki Tours.

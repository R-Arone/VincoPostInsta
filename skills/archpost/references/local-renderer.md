# Renderizador local

Use quando não houver um exportador apropriado ou quando for importante manter fotos e tipografia separadas. Requer Python 3.9+ e Pillow 9.1+. O script não acessa rede nem configura serviços. Execute a partir de qualquer pasta com caminhos absolutos ou resolvíveis:

```sh
python scripts/render.py caminho/composicao.json --out caminho/exportacao
```

## Composição

A composição é editável. Organize assets de imagem e fontes no mesmo diretório do JSON ou em subpastas e referencie por caminhos relativos. Use coordenadas em pixels. Dimensões padrão de 1080 × 1350 ou 1080 × 1920 quando `format` for `reel`. Cada slide possui `alt`, `background` opcional e `layers` na ordem de desenho, do fundo para a frente. Camadas:

| `type` | Campos |
|---|---|
| `image` | `path`, `box: [x,y,largura,altura]`, `crop: [x,y]` com âncora de 0 a 1 (opcional, centro por padrão), `fit: "cover" ou "contain"` (opcional, `cover` por padrão) |
| `rect` | `box`, `fill` como `#RGB`, `#RRGGBB` ou `#RRGGBBAA` |
| `line` | `points: [[x,y], ...]`, `fill`, `width` em pixels (opcional) |
| `text` | `box`, `text`, `size` em pixels, `min_size`, `font`, `color`, `align: "left", "center" ou "right"` e `line_gap` em pixels (campos depois de `size` são opcionais) |

Use `fonts` para mapear nomes de estilo a fontes locais em caminhos relativos. Os nomes padrão `sans`, `sans-bold`, `serif` e `serif-bold` usam fontes de sistema; respeite as licenças ao incluir arquivos no projeto. Sem `min_size`, a fonte mantém o tamanho escolhido e gera erro se não couber. Com `min_size`, o script pode reduzir até esse limite e falha se ainda houver transbordamento. Valide resumo e margens por inspeção visual.

```json
{
  "format": "carousel",
  "size": [1080, 1350],
  "fonts": {},
  "slides": [
    {
      "alt": "Uma foto de sala com o título Luz em salas pequenas.",
      "background": "#F1EDE4",
      "layers": [
        {"type": "image", "path": "assets/sala.png", "box": [0,0,1080,840]},
        {"type": "text", "box": [84,910,912,320], "text": "Luz em salas pequenas",
         "font": "serif", "size": 92, "color": "#1F1B17"}
      ]
    }
  ]
}
```

O renderizador grava `slides/`, `preview.png` e `manifest.json`. Use um diretório de saída novo em cada reexportação. Mantenha os prompts e fontes no projeto. Para um Reel, defina `format: "reel"` e opcionalmente `seconds` em cada cena (3 s por padrão). O script exporta `cover.png` e um MP4 silencioso de cortes secos. Procura FFmpeg com H.264; se faltar, usa OpenCV e MPEG-4 Part 2. Registre o codec alternativo e verifique sua aceitação no destino. A opção `--frames-only` gera os quadros para renderização por outra ferramenta. Se a saída precisar de movimento, áudio ou cortes complexos, use uma ferramenta de vídeo compatível e retenha os frames.

# VincoPostInsta

A **Archpost** é uma skill para planejar e produzir conteúdo de arquitetura e interiores para Instagram. Ela transforma um tema, um perfil de referência e imagens de projeto em carrosséis, infográficos, posts estáticos ou Reels. O fluxo inclui legenda, textos alternativos, prévia e composição editável.

## Instalação

### Codex

Copie a pasta inteira `skills/archpost` para `~/.agents/skills/archpost` para usar em qualquer projeto, ou para `.agents/skills/archpost` dentro de um projeto. Invoque com `$archpost`.

### Claude Code

Copie a pasta inteira `skills/archpost` para `~/.claude/skills/archpost` ou para `.claude/skills/archpost` no projeto. Invoque com `/archpost`.

### Claude no navegador

Coloque somente a pasta `skills/archpost` num ZIP, com `archpost/SKILL.md` na raiz do pacote. No PowerShell, a partir da raiz deste repositório:

```powershell
Compress-Archive -Path .\skills\archpost -DestinationPath .\archpost-claude.zip
```

No Claude, habilite a execução de código e criação de arquivos e use **Customize → Skills** para enviar o ZIP. A Anthropic documenta suporte a skills no plano Free e nos planos pagos, sujeito às configurações da conta. Para scripts ou integrações que precisem de ferramentas locais, prefira o Claude Code.

- [Skills no Codex](https://learn.chatgpt.com/docs/build-skills)
- [Skills no Claude Code](https://code.claude.com/docs/en/skills)
- [Skills no Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

## Primeiro pedido

> Use a Archpost para criar um carrossel de cinco slides sobre luz indireta na sala. Use as fotos anexadas, preserve portas e janelas, siga meu preset de marca e entregue PNGs, legenda e um arquivo editável para o Canva.

Para seguir um perfil, informe o @usuário ou link. Se a grade ou as páginas internas estiverem bloqueadas, forneça capturas autorizadas. Para reutilizar a assinatura e o encerramento, guarde um perfil e um preset de marca na pasta privada do projeto.

## Ferramentas e limites

| Etapa | Recursos |
|---|---|
| Roteiro, legenda e estilo | Funciona a partir da skill e de referências acessíveis no assistente. |
| Fotos e renders | Use fotos autorizadas, renders exportados do projeto ou um gerador de imagens disponível. O Claude pode trabalhar com suas imagens e com conectores autorizados. A geração fotográfica exige um gerador disponível no ambiente. |
| SketchUp e LayOut | Use vistas PNG do modelo e PNGs ou PDFs das pranchas. Os exemplos de exportação Ruby rodam no aplicativo compatível. |
| Canva | Use o conector quando houver acesso de edição ou importe o PPTX exportado. Confira fontes, recortes e quebras de linha após a importação. |
| Exportação local | PNG com Python 3.9+ e Pillow. Reels com FFmpeg ou OpenCV. PPTX com Node.js 20.9+ e as dependências do pacote da skill. |

Consulte [os fluxos de projeto](skills/archpost/references/project-and-canva.md), [as instruções de estilo](skills/archpost/references/style-reproduction.md) e [o formato da composição](skills/archpost/references/local-renderer.md).

## Teste local

A composição de exemplo usa formas e texto próprios. Execute a partir da raiz:

```sh
python -m pip install -r skills/archpost/requirements.txt
python skills/archpost/scripts/render.py examples/composition.json --out outputs/demo
```

Para obter um arquivo editável para o Canva:

```sh
npm install --prefix skills/archpost
node skills/archpost/scripts/export_canva.mjs examples/composition.json outputs/demo-editavel.pptx
```

Os scripts de exportação trabalham com arquivos locais. A composição JSON, as fotos originais e as caixas de texto ficam separadas.

## Estrutura

- [`skills/archpost/`](skills/archpost/) contém a skill, o preset genérico, as referências e os scripts.
- [`examples/`](examples/) contém uma composição demonstrativa.
- Mantenha fotos, pranchas, perfis de marca e resultados de clientes na pasta privada do projeto. Revise o diff antes de enviar materiais ao GitHub.

Os formatos e marcas citados identificam as ferramentas com que o fluxo pode trabalhar. A publicação de posts continua sob controle do usuário.

# Etapa 07: acabamento

Opcional. `python scripts/pipeline.py run <projeto> --etapas 7` grava `07-acabamento/prompt.md` com um prompt por câmera. Se houver um gerador de imagens (por exemplo o do ChatGPT), anexe o render e o prompt, e salve o resultado em `07-acabamento/ia/<camera>.png`. Rodar de novo compara a geometria da imagem de IA com o render e grava `verificacao.json`; se paredes ou vãos mudaram, a etapa falha e cita a câmera. Sem imagem de IA, o status fica "aguardando imagem de IA" e o render do Cycles segue como imagem final. O Claude não gera imagens.

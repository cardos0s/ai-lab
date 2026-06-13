# 👁️ Eye Controlled Mouse

Controle do cursor do mouse pelo **movimento dos olhos**, em tempo real, usando a webcam. Projeto de visão computacional com **OpenCV**, **MediaPipe** e **PyAutoGUI**.

## Como funciona
1. **MediaPipe Face Mesh** detecta os pontos de referência (*landmarks*) faciais a cada frame
2. Os landmarks da íris (índices 474–478) mapeiam o olhar para coordenadas da tela
3. **PyAutoGUI** move o cursor para a posição correspondente
4. Quando o olho **pisca** (distância entre as pálpebras abaixo de um limiar), dispara um clique

## Rodando
```bash
pip install -r requirements.txt
python main.py
```
> Requer uma webcam. Pressione com a janela "Eye Controlled Mouse" em foco para encerrar.

## Conceitos demonstrados
- Detecção facial e de landmarks com **MediaPipe**
- Mapeamento de coordenadas câmera → tela
- Detecção de piscada por geometria dos pontos da pálpebra
- Acessibilidade — interação sem as mãos

## Aplicação real
A mesma base de rastreamento ocular inspira o **Aurora**, meu ecossistema de acessibilidade visual.

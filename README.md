# Ritmada Arcade (Desktop Pro)

Front-end desktop profissional para jogar ROMs com interface estilo arcade.
Feito em Python + PySide6, com player embutido baseado em EmulatorJS.

## Recursos
- Interface desktop arcade (biblioteca + capa + tela grande)
- Importar ROM por botão, pasta inteira ou drag-and-drop
- Biblioteca persistente (`library/library.json`) com busca, filtro por sistema e favoritos
- Capas automáticas (baixa do Libretro thumbnails quando possível; gera capa placeholder local quando não encontra)
- Perfis de controle (teclado/gamepad) com editor de mapeamento
- Temas (Arcade Green, Neon Purple, Retro Amber, Ice Blue)
- Configurações de volume, mute, scanlines, shader/filtro e proporção
- Tela cheia (F11), recarregar, menu de contexto, contador de jogadas/último jogado
- Pastas dedicadas: `roms/`, `bios/`, `covers/`, `profiles/`

## Como rodar (modo dev)
```powershell
cd "C:\Users\wello\OneDrive\Desktop\emulador de jogos\RitmadaArcade"
python -m pip install PySide6 pillow
python main.py
```
Ou use `iniciar_ritmada_arcade.bat`.

## Como usar
1. Abra o Ritmada Arcade.
2. Importe uma ROM (ou arraste para a janela).
3. Dê duplo clique no jogo na biblioteca (ou selecione e clique em **Jogar**).
4. Abra **Config** para trocar tema, perfil de controle, volume, shader etc.

## Atalhos
- `Ctrl+O`: importar ROM
- `Ctrl+F`: buscar
- `Ctrl+,`: configurações
- `Enter`: jogar selecionado
- `F11`: tela cheia
- `F1/F2`: salvar/carregar estado (dentro do EmulatorJS)

## BIOS
Coloque BIOS em `bios/` (PS1/PSP/NDS/Saturn podem exigir).

## Build .exe (standalone)
Já incluí um script de build:
```powershell
cd "C:\Users\wello\OneDrive\Desktop\emulador de jogos\RitmadaArcade"
.\build_exe.bat
```
O executável sai em `dist\RitmadaArcade\RitmadaArcade.exe`.

## Notas
- Na primeira execução de um core, o EmulatorJS baixa o core pela internet (depois fica em cache).
- Saves/estados do emulador ficam no perfil do WebEngine embutido.
- A compatibilidade depende do core/ROM e dos recursos da máquina.

from ursina import *
import pandas as pd
import numpy as np
import hashlib

# 1. Inicialização
app = Ursina()

# 2. Configuração de Janela FullHD Blindada
window.title = "MAXWELL-DEYWE BEC FORENSIC VIEWER (FullHD)"
window.color = color.black
window.exit_button.visible = False
window.fps_counter.enabled = True

# Protocolo para forçar 1080p sem interferência do OS
window.borderless = True
window.size = Vec2(1920, 1080)
window.forced_aspect_ratio = 1.777
window.center_on_screen()

# 3. Carregamento Harpia
try:
    df = pd.read_parquet("bec_dataset.parquet")
    frames_unique = df['frame'].unique()
    frames_list = [df[df['frame'] == f].sort_values(['x', 'y']) for f in frames_unique]
    grid_size = int(np.sqrt(len(frames_list[0])))
except Exception as e:
    print(f"❌ Erro Crítico: {e}")
    application.quit()

# 4. Geometria Proporcional (Pico Positivo)
terrain = Entity(model=Mesh(
    vertices=[Vec3(0,0,0) for _ in range(grid_size**2)],
    triangles=[(i, i+1, i+grid_size) for x in range(grid_size-1) for y in range(grid_size-1) for i in [x*grid_size+y] for _ in [0]] +
              [(i+1, i+grid_size+1, i+grid_size) for x in range(grid_size-1) for y in range(grid_size-1) for i in [x*grid_size+y] for _ in [0]],
    mode='triangle'
), double_sided=True, scale=2.0)

# 5. HUD de Auditoria Harpia (Escalonado para 1080p)
info_panel = Entity(parent=camera.ui, model='quad', scale=(0.5, 0.25), origin=(0.5, 0.5), position=(0.88, 0.45), color=color.black66)
title_txt = Text(text="SOPHY-MED: QUANTUM CORE", position=(-0.85, 0.45), scale=1.2, color=color.cyan)
hash_txt = Text(text="HASH: VALIDATING", position=(-0.85, 0.40), scale=0.8) 
status_txt = Text(text="INTEGRIDADE: AGUARDANDO", position=(-0.85, 0.35), scale=0.9)
frame_txt = Text(text="FRAME ANALISADO: 0", position=(-0.85, 0.30), scale=0.8)

idx = 0

def update():
    global idx
    current_data = frames_list[idx]
    zs, xs, ys = current_data['z'].values, current_data['x'].values, current_data['y'].values
    stored_hash = current_data['sha256_signature'].iloc[0]

    terrain.model.vertices = [Vec3(xs[i], zs[i], ys[i]) for i in range(len(zs))]
    terrain.model.colors = [lerp(color.blue, color.cyan, clamp(z*0.5, 0, 1)) for z in zs]

    check_content = "".join(current_data['x'].map('{:.6f}'.format) + 
                            current_data['y'].map('{:.6f}'.format) + 
                            current_data['z'].map('{:.6f}'.format))
    calc_hash = hashlib.sha256(check_content.encode()).hexdigest()

    frame_txt.text = f"FRAME ANALISADO: {idx}"
    hash_txt.text = f"SHA-256: {calc_hash[:32]}..."
    
    if calc_hash == stored_hash:
        status_txt.text = "VEREDITO: DADOS ÍNTEGROS (HARPIA-EYE)"; status_txt.color = color.green
    else:
        status_txt.text = "!!! VIOLAÇÃO DE FASE DETECTADA !!!"; status_txt.color = color.red

    terrain.model.generate()
    idx = (idx + 1) % len(frames_list)

EditorCamera() 
app.run()

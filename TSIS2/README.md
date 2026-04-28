# TSIS 2: Paint Application — Extended Drawing Tools

## Features

- Pencil freehand drawing
- Straight line with live preview
- Brush sizes: small 2px, medium 5px, large 10px
- Rectangle, circle, square, right triangle, equilateral triangle, rhombus
- Eraser
- Color picker
- Flood-fill tool
- Text tool
- Ctrl+S canvas saving with timestamped PNG filename

## Run

```bash
cd TSIS2
pip3 install pygame
python3 paint.py
```

## Controls

- Mouse: draw/select tools
- 1: small brush
- 2: medium brush
- 3: large brush
- Ctrl+S: save canvas
- Text tool: click canvas, type text, Enter to confirm, Escape to cancel

## GitHub example

```bash
git init
git add .
git commit -m "Add TSIS2 extended paint application"
git branch -M main
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
```

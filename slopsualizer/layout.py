def compute_rects(grid, width, height):
    cols = grid.get("cols", 2)
    rows = grid.get("rows", 2)
    gap = grid.get("gap", 16)
    margin = grid.get("margin", 24)
    inner_w = width - 2 * margin - (cols - 1) * gap
    inner_h = height - 2 * margin - (rows - 1) * gap
    cell_w = inner_w / cols
    cell_h = inner_h / rows
    rects = []
    for mod in grid.get("_modules", []):
        cell = mod["cell"]
        c, r = cell["col"], cell["row"]
        cs, rs = cell.get("col_span", 1), cell.get("row_span", 1)
        x = margin + c * (cell_w + gap)
        y = margin + r * (cell_h + gap)
        w = cs * cell_w + (cs - 1) * gap
        h = rs * cell_h + (rs - 1) * gap
        rects.append((int(x), int(y), int(w), int(h)))
    return rects

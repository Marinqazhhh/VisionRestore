"""Render paired differences as a dependency-free SVG chart."""
def plot(rows):
    data = {(r[0], r[1], r[2]): r[4] for r in rows}
    pairs = [(s, n, data[s, n, "backprojection"] - data[s, n, "bicubic"])
             for s in (2, 4) for n in (0, 4, 12)]
    bound = max(abs(v) for _, _, v in pairs)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="840" height="405" viewBox="0 0 840 405">',
           '<rect width="840" height="405" rx="14" fill="#f3f6f7"/>',
           '<g font-family="DejaVu Sans,sans-serif" fill="#152d40">']
    def label(x, y, text, size=15, anchor="start", color="#152d40"):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}">{text}</text>')
    label(30, 39, "Does a closer match to the input improve reconstruction?", 22)
    label(30, 70, "Mean PSNR change in dB   /   Four back-projection steps relative to bicubic", 15)
    label(32, 113, "Scale")
    label(119, 113, "Noise σ")
    label(466, 113, "0", 14, "middle")
    label(436, 113, "Lower PSNR", 14, "end", "#aa4329")
    label(495, 113, "Higher PSNR", 14, "start", "#076c60")
    svg.append('<path d="M466 124 V377 M30 250 H808" stroke="#adbec6"/>')
    for i, (s, n, v) in enumerate(pairs):
        y = 145 + i*40 + (10 if i >= 3 else 0)
        label(39, y+5, f"{s}×")
        label(144, y+5, str(n), anchor="middle")
        width = 216 * abs(v) / bound
        left = 466-width if v < 0 else 466
        color = "#aa4329" if v < 0 else "#08786c"
        svg.append(f'<rect x="{left:.3f}" y="{y-10}" width="{width:.3f}" height="20" rx="3" fill="{color}"/>')
        label(left-8 if v < 0 else left+width+8, y+5, f"{v:+.2f}", 14, "end" if v < 0 else "start", color)
    return "\n".join(svg + ["</g></svg>"])

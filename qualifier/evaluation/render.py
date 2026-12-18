"""Draw a placements JSON to PNG (headless; inspection only, checking is validator.py).
Usage: python render.py input.json output.json out.png
"""
import json
import sys


def render(inp_path, out_path, png_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon as MplPoly

    inp = json.load(open(inp_path, encoding="utf-8"))
    out = json.load(open(out_path, encoding="utf-8"))
    rad = {p["id"]: p.get("radius") for p in inp["pieces"]}
    L, W = inp["L"], inp["W"]
    fig, ax = plt.subplots(figsize=(24, 6.5))
    ax.add_patch(plt.Rectangle((0, 0), L, W, fill=False, lw=1.5))
    cmap = plt.get_cmap("tab20")
    pls = out.get("placements", [])
    for pl in pls:
        c = cmap(pl["set_id"] % 20)
        if "center" in pl:
            ax.add_patch(Circle(pl["center"], rad[pl["piece_id"]], fc=c, ec="k", lw=0.3))
        else:
            ax.add_patch(MplPoly(pl["vertices"], closed=True, fc=c, ec="k", lw=0.3))
    ax.set_xlim(-20, L + 20)
    ax.set_ylim(-20, W + 20)
    ax.set_aspect("equal")
    ax.set_title(f"{out_path}  sets={len({p['set_id'] for p in pls})}")
    plt.tight_layout()
    plt.savefig(png_path, dpi=80)
    plt.close(fig)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    render(*sys.argv[1:4])

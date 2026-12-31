"""Renders assets/hero.svg: a fighter jet, a drone and a rocket over clouds at dusk (Blender Cycles)."""
import base64, math, os
import bpy
from mathutils import Vector

W, H, SPP, OUT = int(os.environ.get("W", 1600)), int(os.environ.get("H", 712)), int(os.environ.get("SPP", 48)), "hero.jpg"
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene


def mat(name, color, metal=0.0, rough=.5, emit=0.0, bump=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = metal, rough
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*color, 1), emit
    if bump:  # panel lines and weathering
        tc, br, no, mx = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexBrick"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMix")
        br.inputs["Scale"].default_value, br.inputs["Mortar Size"].default_value = 1.0, .006
        br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = 1.1, .62
        for k, f in (("Color1", 1), ("Color2", .92), ("Mortar", .55)):
            br.inputs[k].default_value = (*[c * f for c in color], 1)
        no.inputs["Scale"].default_value = 1.6; no.inputs["Detail"].default_value = 8
        mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = .45
        l.new(tc.outputs["Object"], br.inputs["Vector"]); l.new(tc.outputs["Object"], no.inputs["Vector"])
        l.new(br.outputs["Color"], mx.inputs[6]); l.new(no.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], b.inputs["Base Color"])
    return m


def mesh(name, verts, faces, m, parent=None, smooth=True, sub=0):
    d = bpy.data.meshes.new(name); d.from_pydata(verts, [], faces); d.update()
    o = bpy.data.objects.new(name, d); S.collection.objects.link(o); d.materials.append(m); o.parent = parent
    if smooth: d.polygons.foreach_set("use_smooth", [True] * len(d.polygons))
    if sub:
        s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = sub
    return o


def loft(name, secs, m, parent, p=2.0, n=32, y0=0, caps=True, sub=0):
    """secs: (x, half-width, half-height, z-centre); p shapes the cross-section."""
    v, f = [], []
    for x, a, b, z in secs:
        for i in range(n):
            t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t)
            v.append((x, y0 + a * math.copysign(abs(c) ** (2 / p), c), z + b * math.copysign(abs(s) ** (2 / p), s)))
    for k in range(len(secs) - 1):
        f += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    if caps: f += [tuple(range(n)), tuple(range(len(v) - n, len(v)))]
    return mesh(name, v, f, m, parent, sub=sub)


def wing(name, root, tip, m, parent, thick=.16):
    """root/tip: (leading x, trailing x, y, z). Diamond-ish airfoil."""
    v = []
    for (le, te, y, z), th in ((root, thick), (tip, thick * .35)):
        side = Vector((0, tip[2] - root[2], tip[3] - root[3])).normalized(); up = Vector((0, -side.z, side.y))
        for fx, ft in ((0, 0), (.12, .7), (.4, 1), (.75, .6), (1, .04), (.75, -.6), (.4, -1), (.12, -.7)):
            q = Vector((le + (te - le) * fx, y, z)) + up * ft * th; v.append(tuple(q))
    f = [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [tuple(range(8)), tuple(range(8, 16))]
    return mesh(name, v, f, m, parent, smooth=False)


def flame(name, x, y, z, r, length, parent, power=60):
    """Exhaust plume: an additive shell that fades along its length, with shock diamonds."""
    n, k, v, f = 24, 40, [], []
    for j in range(k):
        t = j / (k - 1); rr = r * (1 - t) ** .75 * (1 + .1 * math.sin(t * 34) * (1 - t)) + .004
        v += [(x - t * length, y + rr * math.cos(6.2832 * i / n), z + rr * math.sin(6.2832 * i / n)) for i in range(n)]
    for j in range(k - 1): f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    N = lambda t: nt.nodes.new("ShaderNode" + t); L = nt.links.new
    tc, sep, mr, ramp, em, tr, add, out, lw, mul, mul2 = N("TexCoord"), N("SeparateXYZ"), N("MapRange"), N("ValToRGB"), N("Emission"), N("BsdfTransparent"), N("AddShader"), N("OutputMaterial"), N("LayerWeight"), N("Math"), N("Math")
    mr.inputs[1].default_value, mr.inputs[2].default_value = x, x - length
    e = ramp.color_ramp.elements; e[0].color, e[1].color, e[1].position = (1, .8, .55, 1), (0, 0, 0, 1), 1
    for p, c in ((.12, (1, .48, .16, 1)), (.4, (.6, .13, .07, 1)), (.7, (.1, .03, .08, 1))): q = e.new(p); q.color = c
    lw.inputs[0].default_value = .5; mul.operation = "SUBTRACT"; mul.inputs[0].default_value = 1; mul2.operation = "MULTIPLY"; mul2.inputs[1].default_value = power
    L(tc.outputs["Object"], sep.inputs[0]); L(sep.outputs[0], mr.inputs[0]); L(mr.outputs[0], ramp.inputs[0]); L(ramp.outputs[0], em.inputs[0])
    L(lw.outputs["Facing"], mul.inputs[1]); L(mul.outputs[0], mul2.inputs[0]); L(mul2.outputs[0], em.inputs[1])
    L(em.outputs[0], add.inputs[0]); L(tr.outputs[0], add.inputs[1]); L(add.outputs[0], out.inputs[0])
    return mesh(name, v, f, m, parent)


def empty(loc, rot, scale=1):
    o = bpy.data.objects.new("e", None); S.collection.objects.link(o)
    o.location, o.rotation_euler, o.scale = loc, [math.radians(a) for a in rot], (scale,) * 3
    return o


grey, dark, metal = mat("grey", (.36, .39, .43), .3, .4, bump=1), mat("dark", (.035, .04, .05), .2, .5), mat("nozzle", (.16, .14, .13), 1, .32)
glass, hot, white, red = mat("glass", (.03, .022, .012), .6, .06), mat("hot", (1, .42, .12), 0, .5, 30), mat("white", (.8, .8, .8), 0, .4), mat("red", (1, .02, .01), 0, .4, 40)


def jet(e):
    loft("body", [(9.6, .02, .02, -.12), (9, .16, .15, -.1), (7.8, .42, .4, -.04), (6.2, .66, .66, .04), (4.6, .82, .86, .12), (2.6, .98, .98, .1), (0, 1.25, .92, .05), (-3, 1.4, .82, .03), (-5.6, 1.35, .7, .05), (-6.6, 1.2, .56, .05)], grey, e, 2.3, sub=1)
    loft("canopy", [(6.7, .05, .04, .62), (6.1, .33, .3, .68), (5.1, .5, .56, .8), (4, .52, .62, .86), (2.8, .42, .46, .88), (1.4, .12, .12, .96)], glass, e, 2, sub=1)
    loft("spine", [(3.2, .3, .3, .85), (1.5, .42, .38, .78), (-2, .4, .3, .66), (-5.5, .2, .12, .6)], grey, e, 2, sub=1)
    for s in (1, -1):
        loft("intake", [(3.7, .46, .6, -.1), (3.2, .5, .64, -.1), (0, .62, .68, -.08), (-4, .66, .62, 0), (-6.3, .6, .56, .04)], grey, e, 4, y0=s * 1.2)
        loft("mouth", [(3.74, .39, .53, -.1), (3.72, .39, .53, -.1)], dark, e, 4, y0=s * 1.2)
        wing("lerx", (5.0, 1, s * .75, .2), (2.2, 1, s * 1.9, .1), grey, e, .07)
        wing("wing", (2.6, -4.3, s * 1.5, .06), (-2.5, -4.0, s * 6.1, -.02), grey, e, .17)
        wing("tail", (-4.3, -7.2, s * 1.5, .0), (-6.9, -8.1, s * 3.9, -.05), grey, e, .1)
        wing("fin", (-2.9, -6.4, s * 1.25, .5), (-5.6, -7.0, s * 2.1, 3.1), grey, e, .1)
        loft("rail", [(-1.6, .03, .03, 0), (-1.9, .1, .1, 0), (-4.6, .1, .1, 0), (-4.7, .06, .06, 0)], dark, e, 2, 12, y0=s * 6.15)
        loft("nozzle", [(-6.1, .6, .6, .05), (-6.8, .62, .62, .05), (-7.7, .47, .47, .05), (-7.7, .42, .42, .05), (-6.6, .5, .5, .05)], metal, e, 2, 20, y0=s * .74, caps=False)
        loft("burner", [(-7.0, .45, .45, .05), (-7.02, .45, .45, .05)], hot, e, 2, 20, y0=s * .74)
        flame("plume", -7.55, s * .74, .05, .4, 5.6, e, 4); flame("core", -7.55, s * .74, .05, .2, 3, e, 9)


def drone(e):
    """Long-winged surveillance UAV."""
    loft("ubody", [(4.2, .05, .05, .1), (3.9, .34, .36, .14), (3, .5, .56, .2), (1.6, .46, .46, .08), (-2, .4, .36, 0), (-4, .26, .26, 0), (-4.4, .1, .1, 0)], grey, e, 2, sub=1)
    loft("ball", [(3.25, .02, .02, -.55), (3.15, .2, .2, -.55), (2.95, .28, .28, -.55), (2.75, .2, .2, -.55), (2.65, .02, .02, -.55)], dark, e)
    for s in (1, -1):
        wing("uw", (.9, -.5, s * .3, .2), (.35, -.25, s * 8.2, .5), grey, e, .1)
        wing("ut", (-3.2, -4.1, s * .15, .1), (-3.8, -4.3, s * 1.9, 1.5), grey, e, .06)
        wing("prop", (-4.42, -4.5, 0, 0), (-4.44, -4.48, s * .5, s * 1.1), dark, e, .03)


def rocket(e):
    """Built along +x, then stood up by its parent."""
    loft("rb", [(16, .02, .02, 0), (15.4, .3, .3, 0), (14, .75, .75, 0), (12.4, 1, 1, 0), (-8, 1, 1, 0)], white, e)
    for x in (9, 1, -6.5): loft("band", [(x, 1.02, 1.02, 0), (x - .7, 1.02, 1.02, 0)], dark, e)
    for s in (1, -1):
        loft("boost", [(5, .02, .02, 0), (3.4, .55, .55, 0), (-8, .6, .6, 0)], white, e, y0=s * 1.65)
        flame("rf", -8, s * 1.65, 0, .7, 14, e, 30)
    flame("rfm", -8, 0, 0, 1.1, 20, e, 36)


def smoke(top, height):
    """Launch trail: a widening column of noisy smoke with soft edges."""
    m = bpy.data.materials.new("smoke"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    N = lambda t: nt.nodes.new("ShaderNode" + t)
    def M(op, a, b=0.0):
        q = N("Math"); q.operation = op
        for i, val in enumerate((a, b)):
            if isinstance(val, (int, float)): q.inputs[i].default_value = val
            else: L(val, q.inputs[i])
        return q.outputs[0]
    out, vol, tc, no, sep = N("OutputMaterial"), N("VolumePrincipled"), N("TexCoord"), N("TexNoise"), N("SeparateXYZ")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = .3, 7
    L(tc.outputs["Object"], no.inputs["Vector"]); L(tc.outputs["Object"], sep.inputs[0])
    x, y, z = sep.outputs
    t = M("DIVIDE", M("SUBTRACT", 0, z), height)
    r = M("DIVIDE", M("SQRT", M("ADD", M("MULTIPLY", x, x), M("MULTIPLY", y, y))), M("ADD", .9, M("MULTIPLY", t, 7)))
    d = M("SUBTRACT", M("MULTIPLY", no.outputs[0], 1.9), M("ADD", r, .12))
    L(M("MULTIPLY", M("MAXIMUM", d, 0), .9), vol.inputs["Density"])
    vol.inputs["Color"].default_value = (.97, .95, .94, 1); L(vol.outputs[0], out.inputs["Volume"])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object
    o.scale = (22, 22, height); o.location = (0, 0, -height / 2); bpy.ops.object.transform_apply(location=True, scale=True)
    o.location = top; o.data.materials.append(m)


# Aircraft. Camera sits at the origin side looking along +y.
jet(empty((8.5, 34, 1.2), (24, -13, 28)))
drone(empty((-11.5, 40, -4.3), (-14, -5, -26), .8))
R = Vector((-14, 190, 23)); rocket(empty(R, (0, -86, 0), .95))
smoke(R + Vector((-.8, 0, -22)), 60)

# Cloud deck: a slab of noise-driven volume.
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 620, -62)); c = bpy.context.object; c.scale = (1700, 1200, 44)
bpy.ops.object.transform_apply(location=True, scale=True)
cm = bpy.data.materials.new("cloud"); cm.use_nodes = True; nt = cm.node_tree; nt.nodes.clear(); N = lambda t: nt.nodes.new("ShaderNode" + t); L = nt.links.new
out, vol, tc, n1, sep, hr, sub_, mr = N("OutputMaterial"), N("VolumePrincipled"), N("TexCoord"), N("TexNoise"), N("SeparateXYZ"), N("MapRange"), N("Math"), N("MapRange")
n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n1.inputs["Roughness"].default_value = .013, 7, .56
for i, val in ((1, -84), (2, -40), (3, .3), (4, .74)): hr.inputs[i].default_value = val
sub_.operation = "SUBTRACT"
for i, val in ((1, 0), (2, .12), (3, 0), (4, .16)): mr.inputs[i].default_value = val
vol.inputs["Color"].default_value = (.98, .97, .97, 1); vol.inputs["Anisotropy"].default_value = .35
L(tc.outputs["Object"], n1.inputs["Vector"]); L(tc.outputs["Object"], sep.inputs[0]); L(sep.outputs[2], hr.inputs[0]); L(n1.outputs[0], sub_.inputs[0]); L(hr.outputs[0], sub_.inputs[1]); L(sub_.outputs[0], mr.inputs[0]); L(mr.outputs[0], vol.inputs["Density"]); L(vol.outputs[0], out.inputs["Volume"])
c.data.materials.append(cm)

# Dusk sky as a vertical gradient, and a low sun.
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); L = nt.links.new
out, bg, tc, sep, rp = N("OutputWorld"), N("Background"), N("TexCoord"), N("SeparateXYZ"), N("ValToRGB")
e = rp.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = 0, (.95, .42, .2, 1), .75, (.008, .02, .07, 1)
for p, col in ((.05, (.85, .36, .22, 1)), (.13, (.27, .17, .26, 1)), (.27, (.05, .07, .18, 1))): q = e.new(p); q.color = col
L(tc.outputs["Generated"], sep.inputs[0]); L(sep.outputs[2], rp.inputs[0]); L(rp.outputs[0], bg.inputs[0]); L(bg.outputs[0], out.inputs[0]); bg.inputs[1].default_value = 1
sun = bpy.data.lights.new("sun", "SUN"); sun.energy, sun.color, sun.angle = 5, (1, .66, .42), .02
so = bpy.data.objects.new("sun", sun); S.collection.objects.link(so); so.rotation_euler = Vector((.8, .25, -.3)).to_track_quat("-Z", "Y").to_euler()

cam = bpy.data.cameras.new("cam"); cam.lens, cam.clip_end = 34, 5000
co = bpy.data.objects.new("cam", cam); S.collection.objects.link(co); co.location = (0, 0, 0); co.rotation_euler = (math.radians(91), 0, 0); S.camera = co
S.render.engine = "CYCLES"; cy = S.cycles; cy.device, cy.samples, cy.use_denoising = "CPU", SPP, True
cy.max_bounces, cy.volume_bounces, cy.transparent_max_bounces = 6, 2, 24
S.render.resolution_x, S.render.resolution_y = W, H
S.view_settings.view_transform = "AgX"; S.view_settings.look = os.environ.get("LOOK", "AgX - Medium High Contrast")
S.render.image_settings.file_format, S.render.image_settings.quality = "JPEG", 86; S.render.filepath = os.path.abspath(OUT)
bpy.ops.render.render(write_still=True)

# Wrap the render in an SVG so the name stays sharp and the engines can flicker.
jpg = base64.b64encode(open(OUT, "rb").read()).decode(); os.remove(OUT)
glow = "".join(f'<circle class="g" cx="{x}" cy="{y}" r="{r}" fill="url(#h)" style="animation-duration:{d}s"/>' for x, y, r, d in ((492, 220, 46, .31), (520, 238, 52, .23), (385, 150, 30, .27)))
label = "Tarqul Alam Opi, AI engineer. LLM apps, RAG systems and automation that ships."
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"); os.makedirs(root, exist_ok=True)
open(os.path.join(root, "hero.svg"), "w", encoding="utf-8").write(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 400" width="900" height="400" role="img" aria-label="{label}">
<style>text{{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;fill:#fff}}.g{{mix-blend-mode:screen;animation:g .3s ease-in-out infinite alternate}}@keyframes g{{from{{opacity:.25}}to{{opacity:.8}}}}.z{{transform-origin:520px 220px;animation:z 16s ease-in-out infinite alternate}}@keyframes z{{to{{transform:scale(1.05)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><radialGradient id="h"><stop stop-color="#ffb070"/><stop offset="1" stop-color="#ff7030" stop-opacity="0"/></radialGradient><linearGradient id="s"><stop stop-color="#141530" stop-opacity=".6"/><stop offset=".45" stop-color="#141530" stop-opacity="0"/></linearGradient><clipPath id="c"><rect width="900" height="400" rx="14"/></clipPath></defs>
<g clip-path="url(#c)"><g class="z"><image width="900" height="400" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{jpg}"/>{glow}</g><rect width="900" height="400" fill="url(#s)"/>
<text x="36" y="74" font-size="42" font-weight="700" letter-spacing="-1.2">Tarqul Alam Opi</text><text x="37" y="106" font-size="19" font-weight="600">AI engineer</text><text x="37" y="132" font-size="16">LLM apps, RAG systems, automation</text></g></svg>
''')

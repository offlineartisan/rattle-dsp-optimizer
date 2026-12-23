"""Draw flat-shaded boxes over the LimboMosh field with hard shadows and motion blur."""

from dataclasses import dataclass
from math import cos, radians, sin

import cairo as ca
import moderngl as gl
import numpy as np

BOX_VERTEX = """#version 330
in vec3 corner; in vec3 normal; in vec2 face;
in vec3 pos; in vec3 size; in vec3 tint; in vec4 edge; in vec2 tilt; in vec3 look;
uniform mat4 view; uniform mat4 sun; uniform bool casting;
flat out vec3 Tint; flat out vec4 Edge; flat out vec3 Look; flat out vec3 Normal; flat out vec2 Dims;
out vec2 Face; out vec4 Lit;
void main() {
    // Boxes stand on their base, which is also the pivot when they rattle.
    vec3 p = (corner + vec3(0, 0.5, 0)) * size;
    float a = tilt.x, b = tilt.y;
    p.xy = mat2(cos(a), sin(a), -sin(a), cos(a)) * p.xy;
    p.zy = mat2(cos(b), sin(b), -sin(b), cos(b)) * p.zy;
    vec4 world = vec4(p + pos, 1);
    Dims = abs(normal.x) > 0.5 ? size.zy : abs(normal.y) > 0.5 ? size.xz : size.xy;
    Face = face * Dims;
    Tint = tint; Edge = edge; Look = look; Normal = normal;
    Lit = sun * world;
    gl_Position = casting ? Lit : view * world;
}
"""

BOX_FRAGMENT = """#version 330
flat in vec3 Tint; flat in vec4 Edge; flat in vec3 Look; flat in vec3 Normal; flat in vec2 Dims;
in vec2 Face; in vec4 Lit;
uniform sampler2DShadow shade; uniform bool casting;
out vec4 pixel;
const float bayer[16] = float[](0., 8., 2., 10., 12., 4., 14., 6., 3., 11., 1., 9., 15., 7., 13., 5.);
void main() {
    // Look is wireframe, opacity, glow. Fades are dithered in 3-pixel cells.
    ivec2 cell = ivec2(gl_FragCoord.xy) / 3 % 4;
    if (Look.y < (bayer[cell.y * 4 + cell.x] + 0.5) / 16.0) discard;
    vec2 rim = min(Face, Dims - Face) / max(fwidth(Face), vec2(1e-6));
    float line = Edge.a > 0.0 ? 1.0 - smoothstep(Edge.a - 0.5, Edge.a + 0.5, min(rim.x, rim.y)) : 0.0;
    if (Look.x > 0.5 && line < 0.5) discard;
    if (casting) { pixel = vec4(0); return; }
    float face = Normal.y > 0.5 ? 1.0 : abs(Normal.z) > 0.5 ? 0.74 : 0.52;
    if (Normal.y > 0.5) {
        vec3 s = Lit.xyz * 0.5 + 0.5;
        face *= mix(0.42, 1.0, texture(shade, vec3(s.xy, s.z - 0.0012)));
    }
    face = mix(face, 1.0, Look.z);
    pixel = vec4(mix(Tint * face, Edge.rgb * mix(face, 1.0, 0.55), line), 1);
}
"""

GROUND_VERTEX = """#version 330
uniform mat4 view; uniform mat4 sun; uniform float level; uniform vec3 centre;
out vec4 Lit;
void main() {
    vec2 c = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2.0 - 1.0;
    vec4 world = vec4(centre.x + c.x * 400.0, level, centre.z + c.y * 400.0, 1);
    Lit = sun * world;
    gl_Position = view * world;
}
"""

GROUND_FRAGMENT = """#version 330
in vec4 Lit; uniform sampler2DShadow shade; uniform float depth; out vec4 pixel;
void main() {
    vec3 s = Lit.xyz * 0.5 + 0.5;
    if (any(lessThan(s.xy, vec2(0))) || any(greaterThan(s.xy, vec2(1)))) discard;
    pixel = vec4(0, 0, 0, depth * (1.0 - texture(shade, vec3(s.xy, s.z - 0.0004))));
}
"""

FULL = """#version 330
out vec2 uv;
void main() { vec2 c = vec2(gl_VertexID == 1, gl_VertexID == 2) * 2.0; uv = c; gl_Position = vec4(c * 2.0 - 1.0, 0, 1); }
"""

DESK = """#version 330
in vec2 uv; uniform sampler2D field; uniform vec4 veil; out vec4 pixel;
void main() { pixel = vec4(mix(texture(field, vec2(uv.x, 1.0 - uv.y)).bgr, veil.rgb, veil.a), 1); }
"""

COPY = """#version 330
in vec2 uv; uniform sampler2D image; uniform float gain; uniform bool flip; out vec4 pixel;
void main() { vec4 v = texture(image, flip ? vec2(uv.x, 1.0 - uv.y) : uv) * gain; pixel = flip ? v.bgra : v; }
"""


def rgb(value):
    return [int(value[i : i + 2], 16) / 255 for i in (0, 2, 4)]


@dataclass
class Camera:
    """An orthographic view: flat like the cards when level, a model when tilted."""

    x: float
    y: float
    z: float
    yaw: float
    pitch: float
    zoom: float  # pixels per world unit
    sx: float = 960.0
    sy: float = 540.0

    def axes(self):
        a, b = radians(self.yaw), radians(self.pitch)
        right = np.array([cos(a), 0, sin(a)])
        toward = np.array([-sin(a) * cos(b), sin(b), cos(a) * cos(b)])
        return right, np.cross(toward, right), toward

    def matrix(self, width, height):
        right, up, toward = self.axes()
        eye = np.array([self.x, self.y, self.z])
        m = np.eye(4)
        m[0, :3] = right * 2 * self.zoom / width
        m[1, :3] = up * 2 * self.zoom / height
        m[2, :3] = -toward / 400
        m[:3, 3] = -m[:3, :3] @ eye
        m[0, 3] += 2 * self.sx / width - 1
        m[1, 3] += 1 - 2 * self.sy / height
        return m

    def screen(self, x, y, z):
        right, up, _ = self.axes()
        d = np.array([x - self.x, y - self.y, z - self.z])
        return self.sx + self.zoom * float(d @ right), self.sy - self.zoom * float(d @ up)


class Boxes:
    """Collect box instances. Every argument broadcasts, so one call can add a whole row."""

    def __init__(self):
        self.parts = []

    def add(
        self, x, y, z, w, h, d, col, edge="70736C", line=0.0, tilt=0.0, lean=0.0, wire=0, alpha=1.0, glow=0.0
    ):
        def tint(v):
            return rgb(v) if isinstance(v, str) else np.asarray(v, float).T

        cols = [x, y, z, w, h, d, *tint(col), *tint(edge), line, tilt, lean, wire, alpha, glow]
        rows = np.stack(np.broadcast_arrays(*[np.atleast_1d(v) for v in cols]), 1).astype("f4")
        self.parts.append(rows[(rows[:, 16] > 0.01) & (rows[:, 3:6].min(1) > 1e-4)])

    def data(self):
        return np.concatenate(self.parts) if self.parts else np.zeros((0, 18), "f4")


def _cube():
    rows = []
    for axis in range(3):
        for sign in (-1, 1):
            n = np.zeros(3)
            n[axis] = sign
            u, v = [(2, 1), (0, 2), (0, 1)][axis]
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1)):
                p = n * 0.5
                p[u], p[v] = a - 0.5, b - 0.5
                rows.append([*p, *n, a, b])
    return np.array(rows, "f4")


class Stage:
    SHADOW = 4096
    ROOM = 60000

    def __init__(self, ctx, width, height):
        self.ctx, self.size = ctx, (width, height)
        self.box = ctx.program(vertex_shader=BOX_VERTEX, fragment_shader=BOX_FRAGMENT)
        self.ground = ctx.program(vertex_shader=GROUND_VERTEX, fragment_shader=GROUND_FRAGMENT)
        self.desk = ctx.program(vertex_shader=FULL, fragment_shader=DESK)
        self.copy = ctx.program(vertex_shader=FULL, fragment_shader=COPY)
        self.instances = ctx.buffer(reserve=self.ROOM * 72, dynamic=True)
        self.cubes = ctx.vertex_array(
            self.box,
            [
                (ctx.buffer(_cube()), "3f 3f 2f", "corner", "normal", "face"),
                (self.instances, "3f 3f 3f 4f 2f 3f/i", "pos", "size", "tint", "edge", "tilt", "look"),
            ],
        )
        self.floor, self.back, self.blit = (
            ctx.vertex_array(p, []) for p in (self.ground, self.desk, self.copy)
        )
        self.depth = ctx.depth_texture((self.SHADOW, self.SHADOW))
        self.depth.compare_func = "<="
        self.depth.filter = (gl.LINEAR, gl.LINEAR)
        self.depth.repeat_x = self.depth.repeat_y = False
        self.casting = ctx.framebuffer(depth_attachment=self.depth)
        self.multi = ctx.framebuffer(
            [ctx.renderbuffer(self.size, 4, samples=8)], ctx.depth_renderbuffer(self.size, samples=8)
        )
        self.single = ctx.framebuffer([ctx.texture(self.size, 4)])
        self.sum = ctx.framebuffer([ctx.texture(self.size, 4, dtype="f2")])
        self.output = ctx.framebuffer([ctx.texture(self.size, 4)])

    def sun(self, centre, reach):
        """Light from the upper left, so shadows fall the way the site's cards cast them."""
        toward = np.array([-0.62, 1.0, -0.34])
        toward /= np.linalg.norm(toward)
        right = np.cross([0, 0, 1.0], toward)
        right /= np.linalg.norm(right)
        up = np.cross(toward, right)
        m = np.eye(4)
        m[0, :3], m[1, :3], m[2, :3] = right / reach, up / reach, -toward / (reach * 3)
        m[:3, 3] = -m[:3, :3] @ np.asarray(centre, float)
        return m

    def draw(self, field, veil, moments):
        """Average the moments of one open shutter over the desk and return a Cairo surface."""
        ctx = self.ctx
        self.sum.clear()
        for boxes, camera, centre, reach, level in moments:
            rows = boxes.data()[: self.ROOM]
            if len(rows):
                self.instances.write(rows.tobytes())
            view, sun = camera.matrix(*self.size), self.sun(centre, reach)
            for program in (self.box, self.ground):
                program["view"].write(view.T.astype("f4").tobytes())
                program["sun"].write(sun.T.astype("f4").tobytes())
            self.casting.use()
            self.casting.clear()
            ctx.enable_only(gl.DEPTH_TEST)
            self.box["casting"] = True
            if len(rows):
                self.cubes.render(instances=len(rows))
            self.box["casting"] = False

            self.multi.use()
            self.multi.clear()
            ctx.enable_only(gl.NOTHING)
            field.use(0)
            self.desk["veil"] = veil
            self.back.render(vertices=3)
            self.depth.use(0)
            if level is not None:
                ctx.enable_only(gl.BLEND)
                ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
                self.ground["level"], self.ground["centre"], self.ground["depth"] = level, tuple(centre), 0.5
                self.floor.render(gl.TRIANGLE_STRIP, vertices=4)
            ctx.enable_only(gl.DEPTH_TEST)
            if len(rows):
                self.cubes.render(instances=len(rows))
            ctx.copy_framebuffer(self.single, self.multi)

            self.sum.use()
            ctx.enable_only(gl.BLEND)
            ctx.blend_func = gl.ONE, gl.ONE
            self.single.color_attachments[0].use(0)
            self.copy["gain"], self.copy["flip"] = 1 / len(moments), False
            self.blit.render(vertices=3)
        ctx.enable_only(gl.NOTHING)
        self.output.use()
        self.sum.color_attachments[0].use(0)
        self.copy["gain"], self.copy["flip"] = 1.0, True
        self.blit.render(vertices=3)
        frame = ca.ImageSurface(ca.FORMAT_RGB24, *self.size)
        frame.flush()
        self.output.read_into(frame.get_data(), components=4)
        frame.mark_dirty()
        return frame

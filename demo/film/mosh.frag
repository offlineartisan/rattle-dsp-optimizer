#version 330
// Feedback pass from offlineartisan.github.io, LimboMosh.tsx (89f277d).
// Fixed to the site's MOSH_DEFAULTS and a stationary pointer.
out vec4 pixel;

uniform sampler2D uPrev;
uniform vec2 uRes;
uniform float uTime;
const float uBlock = 64.0;
const float uMotion = 0.35;
const float uDecay = 0.79;
const float uNoiseEat = 1.91;
const float uDrift = 2.1;
const float uInput = 0.55;
const float uEmission = 0.12;
const float uSplit = 4.61;
const float uGrain = 0.5;
const float uMaxLuma = 0.42;
const vec2 uVel = vec2(0.0);
uniform float uIFrame;

float hash(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}

vec2 flow(vec2 p, float t) {
  float s = 3.1;
  float a = sin(p.x * s + t * 0.7) + cos(p.y * s * 1.3 - t * 0.5);
  float b = cos(p.x * s * 1.1 - t * 0.4) + sin(p.y * s * 0.9 + t * 0.6);
  return vec2(b, -a);
}

void main() {
  vec2 uv = gl_FragCoord.xy / uRes;

  vec2 blocks = max(uRes / max(uBlock, 1.0), vec2(1.0));
  vec2 buv = (floor(uv * blocks) + 0.5) / blocks;

  vec2 mot = flow(buv, uTime) * uDrift;
  mot += uVel * uInput;
  mot *= uMotion;

  float n = hash(buv + floor(uTime * 12.0));
  mot = max(abs(mot) - n * uNoiseEat, vec2(0.0)) * sign(mot);

  vec2 disp = mot * uBlock / uRes;

  vec2 dir = normalize(disp + vec2(1e-5));
  vec2 sp = dir * (uSplit / uRes.x);
  float r = texture(uPrev, uv + disp - sp).r;
  float g = texture(uPrev, uv + disp).g;
  float b = texture(uPrev, uv + disp + sp).b;
  vec3 recycled = vec3(r, g, b) * uDecay;

  float seed = hash(buv * 7.31 + floor(uTime * 3.0) * 1.7);
  float bedSeed = hash(buv * 2.13 + floor(uTime * 0.7) * 3.1);

  vec3 tint = mix(vec3(0.55, 0.96, 1.0), vec3(1.0, 0.24, 0.78), step(0.5, hash(buv * 3.7)));

  float bed = smoothstep(0.35, 1.0, bedSeed) * uEmission * 0.85;

  float hit = step(1.0 - uEmission * 0.4, seed) * (0.45 + 0.55 * hash(buv * 11.7));

  vec3 fresh = (bed + hit) * tint;

  vec3 col = recycled + fresh;

  col += (hash(uv * uRes + uTime) - 0.5) * uGrain * 0.1;

  col = mix(col, fresh, uIFrame);

  col = max(col, vec3(0.0));
  float luma = dot(col, vec3(0.2126, 0.7152, 0.0722));
  if (luma > uMaxLuma) {
    col *= uMaxLuma / luma;
  }

  pixel = vec4(clamp(col, 0.0, 1.0), 1.0);
}

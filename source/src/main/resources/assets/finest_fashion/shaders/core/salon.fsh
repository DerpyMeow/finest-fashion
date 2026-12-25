#version 150

uniform sampler2D Sampler0;
uniform sampler2D Sampler1;
uniform vec4 Clip;
uniform vec2 Frame;
uniform float Fade;
uniform float Glass;
uniform vec3 Eye;
uniform float Clock;
uniform vec3 Day;
uniform vec3 Hearth;
uniform vec3 Wax;
uniform vec3 Air;
uniform vec3 Sky;

in vec4 light;
in vec2 place;
in vec3 facing;
in vec3 spot;
flat in int tile;
flat in int kind;

out vec4 fragColor;

// The order of library/generators/salon.py.
const int MATTE = 0, POLISH = 1, GILT = 2, MARBLE = 3, VELVET = 4, FLAME = 5, PANE = 6, EMBER = 7, MIRROR = 8, PETAL = 9;

vec4 pick(vec2 shift) {
    // The gowns on the racks have a sheet of their own.
    if (tile == 26) { return texture(Sampler0, place); }
    bool large = tile == 16 || tile == 17;
    vec2 size = large ? vec2(0.25, 0.5) : vec2(0.125, 0.25);
    int far = tile - 18;
    vec2 base = tile < 16 ? vec2(float(tile & 3), float(tile >> 2)) * size : large ? vec2(0.5, tile == 16 ? 0.0 : 0.5) : vec2(0.75 + 0.125 * float(far & 1), 0.25 * float(far >> 1));
    vec2 dx = dFdx(place), dy = dFdy(place);
    float n = large ? 1024.0 : 512.0;
    float level = clamp(0.5 * log2(max(dot(dx, dx), dot(dy, dy)) * n * n), 0.0, 4.0);
    float rim = 0.5 * exp2(level) / n;
    vec2 at = clamp(fract(place + shift), rim, 1.0 - rim);
    return textureGrad(Sampler0, base + at * size, dx * size, dy * size);
}
float shine(vec3 n, vec3 l, vec3 v, float power) { return pow(max(dot(n, normalize(l + v)), 0.0), power); }
// What a polished thing sees of the room: a dark floor, warm walls, two bright windows, the fire.
vec3 room(vec3 r) {
    vec3 c = mix(vec3(0.10, 0.06, 0.04), vec3(0.62, 0.52, 0.40), smoothstep(-0.5, 0.6, r.y)) * (Day * 0.35 + Wax * 0.45 + Air);
    float window = smoothstep(0.90, 0.97, dot(r, normalize(vec3(-0.45, 0.22, -0.86)))) + smoothstep(0.90, 0.97, dot(r, normalize(vec3(0.45, 0.22, -0.86))));
    c += Sky * window * 0.9;
    c += Hearth * smoothstep(0.80, 0.98, dot(r, normalize(vec3(0.97, -0.10, 0.02)))) * 0.8;
    return c + Wax * smoothstep(0.93, 1.0, dot(r, normalize(vec3(0.0, 0.95, -0.3)))) * 0.8;
}
void main() {
    if (dot(Clip.xyz, spot) + Clip.w < 0.0) { discard; }
    // What stands between her and whoever looks at her thins out grain by grain.
    if (Fade < 0.999 && fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(0.06711056, 0.00583715)))) > Fade) { discard; }
    vec3 v = normalize(Eye - spot);
    vec3 n = normalize(facing);
    if (dot(n, v) < 0.0) { n = -n; }
    if (kind == FLAME) {
        float x = (place.x - 0.25) / 0.23, y = clamp((0.48 - place.y) / 0.46, 0.0, 1.0);
        float beat = Clock * 7.0 + spot.x * 9.0 + spot.z * 7.0;
        x += 0.22 * y * sin(beat + y * 5.0);
        float wide = 0.62 * pow(max(1.0 - y, 0.0), 0.62) * pow(y + 0.05, 0.36) * 1.5;
        float body = smoothstep(1.0, 0.25, abs(x) / max(wide, 0.02)) * smoothstep(1.0, 0.82, y + 0.08 * sin(beat * 1.7));
        vec3 c = mix(vec3(1.0, 0.42, 0.08), vec3(1.0, 0.86, 0.50), body * (1.0 - 0.55 * y));
        fragColor = vec4(c * body, body * 0.55);
        return;
    }
    vec3 paint = pick(vec2(0.0)).rgb;
    float grain = dot(paint, vec3(0.30, 0.59, 0.11));
    paint *= paint;
    vec3 day = light.r * Day, fire = light.g * Hearth, wax = light.b * Wax;
    vec3 fall = day + fire + wax + Air * (0.25 + 0.75 * light.a);
    vec3 color = paint * fall;
    float edge = 1.0 - max(dot(n, v), 0.0);
    vec3 toWindow = normalize(vec3(spot.x < 0.0 ? -4.05 : 4.05, 2.4, -6.0) - spot), toFire = normalize(vec3(5.8, 0.3, 0.1) - spot), toWax = normalize(vec3(0.0, 3.8, -1.55) - spot);
    if (kind == PANE) {
        color = paint * Sky * 1.7;
    } else if (kind == EMBER) {
        float glow = 0.65 + 0.35 * sin(Clock * 1.3 + spot.z * 21.0) * sin(Clock * 0.7 + spot.x * 33.0);
        color = paint * 2.6 * glow * Hearth + paint * fall * 0.5;
    } else if (kind == GILT) {
        vec3 r = reflect(-v, normalize(n + (grain - 0.65) * 0.25));
        color = paint * (fall * 0.55 + room(r) * 1.9) + vec3(1.0, 0.86, 0.60) * (shine(n, toWindow, v, 60.0) * day * 0.8 + shine(n, toFire, v, 40.0) * fire + shine(n, toWax, v, 50.0) * wax * 0.9);
    } else if (kind == MIRROR) {
        if (Glass > 0.5) {
            // Old silvered glass: the room itself, a little warmer, softer and darker towards the rim.
            vec2 at = gl_FragCoord.xy / Frame, e = 0.7 / Frame;
            vec3 seen = (texture(Sampler1, at + e).rgb + texture(Sampler1, at - e).rgb + texture(Sampler1, at + vec2(e.x, -e.y)).rgb + texture(Sampler1, at + vec2(-e.x, e.y)).rgb) * 0.25;
            fragColor = vec4(seen * vec3(0.955, 0.950, 0.925) + vec3(0.018, 0.016, 0.012) + 0.10 * pow(edge, 4.0), 1.0);
            return;
        }
        color = room(reflect(-v, n)) * vec3(0.95, 0.97, 1.0) * 0.95 + paint * fall * 0.25;
    } else if (kind == POLISH || kind == MARBLE) {
        float gloss = kind == MARBLE ? 0.16 : 0.10 + 0.22 * grain;
        float schlick = 0.05 + 0.60 * pow(edge, 5.0);
        color += room(reflect(-v, n)) * schlick * (0.35 + 0.65 * light.a) * (kind == MARBLE ? 1.0 : 0.8) * (0.6 + 0.8 * grain);
        color += gloss * (shine(n, toWindow, v, 42.0) * day * 1.3 + shine(n, toFire, v, 28.0) * fire + shine(n, toWax, v, 34.0) * wax);
    } else if (kind == VELVET) {
        color = paint * fall * mix(0.78, 1.25, pow(edge, 1.5)) + paint * fall * 0.7 * pow(edge, 3.0);
    } else if (kind == PETAL) {
        color = paint * (fall * 1.05 + 0.18 * day);
    }
    // Light eyes adapt to, and back to what the screen expects.
    color = 1.0 - exp(-color * 1.55);
    fragColor = vec4(sqrt(color), 1.0);
}

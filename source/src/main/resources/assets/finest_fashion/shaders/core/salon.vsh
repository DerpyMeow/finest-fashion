#version 150

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;
in vec3 Normal;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform float Clock;

out vec4 light;
out vec2 place;
out vec3 facing;
out vec3 spot;
flat out int tile;
flat out int kind;

void main() {
    kind = UV2.x >> 5;
    tile = UV2.x & 31;
    float free = float(UV2.y) / 255.0;
    vec3 p = Position;
    if (kind == 5) {
        // Flames lean and stretch, each in its own time.
        float beat = Clock * 5.5 + dot(floor(Position.xz * 9.0), vec2(1.7, 2.9));
        p.x += free * free * 0.018 * (sin(beat) + 0.6 * sin(beat * 2.3 + 1.0));
        p.z += free * free * 0.018 * (sin(beat * 0.9 + 2.0) + 0.5 * sin(beat * 2.7));
    } else if (free > 0.0) {
        // Curtains and flowers breathe a little.
        p += Normal * free * 0.012 * sin(Clock * 0.55 + Position.x * 2.1 + Position.y * 1.3 + Position.z * 1.7);
    }
    gl_Position = ProjMat * ModelViewMat * vec4(p, 1.0);
    light = vec4(Color.rgb * Color.rgb * 4.0, Color.a);
    place = UV0;
    facing = Normal;
    spot = p;
}

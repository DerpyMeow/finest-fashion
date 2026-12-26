#version 150

#moj_import <fog.glsl>

uniform sampler2D Sampler0;

uniform mat3 IViewRotMat;
uniform vec4 ColorModulator;
uniform vec3 Light0_Direction;
uniform vec3 Light1_Direction;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;

in float vertexDistance;
in vec4 shade;
in vec4 lamp;
in vec2 place;
in vec3 facing;
in vec3 sight;
flat in int cloth;
flat in vec3 tint;

out vec4 fragColor;

// The order of Atelier.CLOTHS.
const int LINEN = 0, SATIN = 1, VELVET = 2, SILK = 3, HAIR = 4, METAL = 5, PEARL = 6, GEM = 7, SKIN = 8, FACE = 9, FUR = 10, SHEER = 11, LACQUER = 12, NIGHT = 13;

float shine(vec3 n, vec3 l, vec3 v, float width) {
    return pow(max(dot(n, normalize(l + v)), 0.0), width);
}

void main() {
    vec4 color = texture(Sampler0, place);
    if (color.a < 0.1) {
        discard;
    }
    // Whoever stands between the lens and the lady gives way softly, in a fine grain.
    if (ColorModulator.a < 0.999 && fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(0.06711056, 0.00583715)))) > ColorModulator.a) {
        discard;
    }
    vec3 n = normalize(facing);
    vec3 v = normalize(sight);
    vec3 l0 = normalize(Light0_Direction);
    vec3 l1 = normalize(Light1_Direction);
    vec3 up = normalize(vec3(0.0, 1.0, 0.0) * IViewRotMat);

    // Highlights work from both sides of a cloth. Its plain brightness stays the one it was painted for.
    float nv = min(abs(dot(n, v)), 1.0);
    float edge = 1.0 - nv;
    float a = dot(n, l0), b = dot(n, l1);
    // The brightness every other creature has, so nobody looks pasted into the world.
    float plain = min(1.0, (max(a, 0.0) + max(b, 0.0)) * 0.6 + 0.4);
    float open = shade.g;
    float sky = 0.5 + 0.5 * dot(n, up);

    vec3 dye = color.rgb * tint;
    float grey = dot(dye, vec3(0.299, 0.587, 0.114));
    float light = plain;
    vec3 gloss = vec3(0.0);

    if (cloth == FACE || cloth == SKIN) {
        // Light reaches a little way round skin, so it never breaks off hard. Its level stays that of the cloth beside it.
        float round = (max(a + 0.30, 0.0) + max(b + 0.30, 0.0)) / 1.30;
        light = mix(plain, min(1.0, round * 0.50 + 0.40), 0.60);
    } else if (cloth == SATIN || cloth == SILK || cloth == NIGHT) {
        // Silk throws the light back in a soft band along each fold and pales where it turns away.
        float power = cloth == SATIN ? 1.0 : 0.55;
        float band = shine(n, l0, v, 9.0) * 0.15 + shine(n, l1, v, 9.0) * 0.15 + (shine(n, l0, v, 36.0) + shine(n, l1, v, 36.0)) * 0.09;
        gloss = mix(dye, vec3(grey + 0.25), 0.35) * (band + 0.16 * pow(edge, 2.5) * sky) * power;
        light = mix(plain, plain * plain, 0.12 * power);
    } else if (cloth == VELVET) {
        // Pile is dark where you look into it and glows along the edge.
        light = plain * mix(0.80, 1.0, edge);
        gloss = mix(dye, vec3(grey), 0.15) * (0.75 * pow(edge, 2.2) * (0.35 + 0.65 * sky)) + 0.05 * pow(edge, 4.0) * sky;
    } else if (cloth == HAIR) {
        // Strands run down over the surface. The light gathers in a ring across them.
        vec3 strand = up - n * dot(n, up);
        strand = normalize(strand + n * (grey - 0.5) * 0.10 + 1e-4);
        vec3 h0 = normalize(l0 + v), h1 = normalize(l1 + v);
        float s0 = dot(strand + n * 0.22, h0), s1 = dot(strand + n * 0.22, h1);
        float ring = pow(sqrt(max(0.0, 1.0 - s0 * s0 / dot(strand + n * 0.22, strand + n * 0.22))), 46.0) * smoothstep(-0.1, 0.5, a);
        ring += pow(sqrt(max(0.0, 1.0 - s1 * s1 / dot(strand + n * 0.22, strand + n * 0.22))), 46.0) * smoothstep(-0.1, 0.5, b);
        gloss = mix(dye, vec3(grey + 0.30), 0.42) * ring * 0.30 + dye * 0.16 * pow(edge, 3.0) * sky;
        light = plain;
    } else if (cloth == METAL || cloth == PEARL || cloth == GEM || cloth == LACQUER) {
        vec3 r = reflect(-v, n);
        float room = smoothstep(-0.25, 0.75, dot(r, up));
        float spark = shine(n, l0, v, 70.0) + shine(n, l1, v, 70.0);
        if (cloth == METAL) {
            light = mix(0.55, 1.12, room);
            gloss = mix(dye, vec3(1.0), 0.45) * spark * 0.75;
        } else if (cloth == PEARL) {
            light = mix(plain, 1.0, 0.35);
            gloss = vec3(1.0, 0.96, 0.97) * (spark * 0.45 + 0.10 * pow(edge, 2.0));
        } else if (cloth == GEM) {
            light = mix(0.62, 1.15, room * nv);
            gloss = mix(dye, vec3(1.0), 0.55) * spark * 0.9 + dye * 0.35 * pow(nv, 6.0);
        } else {
            gloss = vec3(0.9) * (shine(n, l0, v, 34.0) + shine(n, l1, v, 34.0)) * 0.30 + vec3(0.10) * pow(edge, 3.0) * sky;
        }
    } else if (cloth == FUR) {
        light = mix(plain, 0.92, 0.25);
        gloss = mix(dye, vec3(1.0), 0.3) * 0.20 * (1.0 - 0.8 * grey) * pow(edge, 2.0) * sky;
    }

    // Shadowed cloth keeps its color. It deepens instead of turning grey.
    // Pale cloth throws light back into its own folds, so white lace never turns to ash.
    vec3 bounce = max(vec3(open), ((open * (2.0404 * dye - 0.3324) + (-4.7951 * dye + 0.6417)) * open + (2.7552 * dye + 0.6903)) * open);
    float level = light * open;
    vec3 deep = dye * mix(vec3(1.0), dye / max(max(dye.r, max(dye.g, dye.b)), 0.001), cloth == SKIN || cloth == FACE ? 0.55 : 0.35);
    vec3 lit = mix(deep, dye, smoothstep(0.35, 0.95, level)) * light * bounce;
    lit += gloss * open * open;

    vec4 result = vec4(lit, color.a) * vec4(ColorModulator.rgb, 1.0) * vec4(1.0, 1.0, 1.0, shade.a);
    result.rgb *= lamp.rgb;
    fragColor = linear_fog(result, vertexDistance, FogStart, FogEnd, FogColor);
}

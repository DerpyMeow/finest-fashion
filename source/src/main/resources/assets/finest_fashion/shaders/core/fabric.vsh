#version 150

#moj_import <fog.glsl>

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV1;
in ivec2 UV2;
in vec3 Normal;

uniform sampler2D Sampler2;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform mat3 IViewRotMat;
uniform int FogShape;

out float vertexDistance;
out vec4 shade;
out vec4 lamp;
out vec2 place;
out vec3 facing;
out vec3 sight;
flat out int cloth;
flat out vec3 tint;

void main() {
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);
    // Players arrive finished and the matrix does nothing. Wooden figures stay on the graphics card and are placed by it.
    vec3 at = (ModelViewMat * vec4(Position, 1.0)).xyz;
    vertexDistance = fog_distance(mat4(1.0), IViewRotMat * at, FogShape);
    shade = Color;
    lamp = texelFetch(Sampler2, UV2 / 16, 0);
    place = UV0;
    facing = mat3(ModelViewMat) * Normal;
    // In the inventory everyone is seen straight on. In the world the eye is the origin.
    sight = ProjMat[3][3] == 1.0 ? vec3(0.0, 0.0, 1.0) : -at;
    cloth = UV1.x;
    // Leather, enamel and trims bring their own color beside the number of the cloth. Zero stands for none.
    int dyed = UV1.y & 65535;
    tint = dyed == 0 ? vec3(1.0) : vec3(float(dyed >> 11) / 31.0, float((dyed >> 5) & 63) / 63.0, float(dyed & 31) / 31.0);
}

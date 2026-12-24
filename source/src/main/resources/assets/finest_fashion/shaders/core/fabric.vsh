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

void main() {
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);
    vertexDistance = fog_distance(ModelViewMat, IViewRotMat * Position, FogShape);
    shade = Color;
    lamp = texelFetch(Sampler2, UV2 / 16, 0);
    place = UV0;
    facing = Normal;
    // In the inventory everyone is seen straight on. In the world the eye is the origin.
    sight = ProjMat[3][3] == 1.0 ? vec3(0.0, 0.0, 1.0) : -Position;
    cloth = UV1.x;
}

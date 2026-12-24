#version 150

uniform sampler2D Sampler0;
uniform vec4 ColorModulator;

in vec2 place;
in vec4 tint;

out vec4 fragColor;

// The game's own picture shader drops everything below one tenth. Soft edges need all of it.
void main() {
    fragColor = texture(Sampler0, place) * tint * ColorModulator;
}
